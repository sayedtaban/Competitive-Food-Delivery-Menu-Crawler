import logging
from datetime import datetime
from typing import Dict, Any
from itemadapter import ItemAdapter
from google.cloud import bigquery
from google.cloud.exceptions import NotFound
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class ValidationPipeline:
    """Validate and clean scraped items"""
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        
        # Add timestamp if not present
        if 'scraped_at' not in adapter or not adapter.get('scraped_at'):
            adapter['scraped_at'] = datetime.utcnow().isoformat()
        
        # Validate required fields based on item type
        if 'platform' in adapter:
            platform = adapter.get('platform', '').lower()
            if platform not in ['doordash', 'ubereats', 'grubhub']:
                logger.warning(f"Invalid platform: {platform}")
                adapter['platform'] = platform
        
        # Clean price fields
        if 'price' in adapter and adapter.get('price'):
            price = adapter['price']
            if isinstance(price, str):
                # Remove currency symbols and whitespace
                price = price.replace('$', '').replace(',', '').strip()
                try:
                    adapter['price'] = float(price)
                except ValueError:
                    logger.warning(f"Could not parse price: {price}")
        
        # Clean rating fields
        if 'rating' in adapter and adapter.get('rating'):
            rating = adapter['rating']
            if isinstance(rating, str):
                try:
                    adapter['rating'] = float(rating)
                except ValueError:
                    logger.warning(f"Could not parse rating: {rating}")
        
        return item


class BigQueryPipeline:
    """Pipeline to store items in Google BigQuery"""
    
    def __init__(self):
        self.project_id = os.getenv('BIGQUERY_PROJECT_ID') or os.getenv('GOOGLE_CLOUD_PROJECT')
        self.dataset_id = os.getenv('BIGQUERY_DATASET_ID', 'food_delivery_data')
        self.client = None
        self.dataset = None
        
        if not self.project_id:
            logger.warning("BIGQUERY_PROJECT_ID not set. BigQuery pipeline will be disabled.")
            return
        
        try:
            self.client = bigquery.Client(project=self.project_id)
            self._ensure_dataset_exists()
            self._ensure_tables_exist()
        except Exception as e:
            logger.error(f"Failed to initialize BigQuery client: {e}")
    
    def _ensure_dataset_exists(self):
        """Create dataset if it doesn't exist"""
        try:
            self.dataset = self.client.get_dataset(self.dataset_id)
            logger.info(f"Dataset {self.dataset_id} already exists")
        except NotFound:
            dataset = bigquery.Dataset(f"{self.project_id}.{self.dataset_id}")
            dataset.location = "US"
            self.dataset = self.client.create_dataset(dataset, exists_ok=True)
            logger.info(f"Created dataset {self.dataset_id}")
    
    def _ensure_tables_exist(self):
        """Create tables if they don't exist"""
        tables = {
            'restaurants': self._get_restaurant_schema(),
            'menu_items': self._get_menu_item_schema(),
            'promotions': self._get_promotion_schema(),
        }
        
        for table_id, schema in tables.items():
            table_ref = self.dataset.table(table_id)
            try:
                self.client.get_table(table_ref)
                logger.info(f"Table {table_id} already exists")
            except NotFound:
                table = bigquery.Table(table_ref, schema=schema)
                self.client.create_table(table)
                logger.info(f"Created table {table_id}")
    
    def _get_restaurant_schema(self):
        """Define schema for restaurants table"""
        return [
            bigquery.SchemaField("platform", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("restaurant_id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("restaurant_name", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("cuisine_type", "STRING"),
            bigquery.SchemaField("address", "STRING"),
            bigquery.SchemaField("city", "STRING"),
            bigquery.SchemaField("zip_code", "STRING"),
            bigquery.SchemaField("rating", "FLOAT"),
            bigquery.SchemaField("review_count", "INTEGER"),
            bigquery.SchemaField("delivery_fee", "FLOAT"),
            bigquery.SchemaField("minimum_order", "FLOAT"),
            bigquery.SchemaField("estimated_delivery_time", "STRING"),
            bigquery.SchemaField("restaurant_url", "STRING"),
            bigquery.SchemaField("scraped_at", "TIMESTAMP", mode="REQUIRED"),
            bigquery.SchemaField("location", "GEOGRAPHY"),
        ]
    
    def _get_menu_item_schema(self):
        """Define schema for menu_items table"""
        return [
            bigquery.SchemaField("platform", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("restaurant_id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("restaurant_name", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("menu_category", "STRING"),
            bigquery.SchemaField("item_name", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("item_description", "STRING"),
            bigquery.SchemaField("price", "FLOAT"),
            bigquery.SchemaField("currency", "STRING"),
            bigquery.SchemaField("item_id", "STRING"),
            bigquery.SchemaField("image_url", "STRING"),
            bigquery.SchemaField("dietary_info", "STRING"),
            bigquery.SchemaField("availability", "BOOLEAN"),
            bigquery.SchemaField("scraped_at", "TIMESTAMP", mode="REQUIRED"),
        ]
    
    def _get_promotion_schema(self):
        """Define schema for promotions table"""
        return [
            bigquery.SchemaField("platform", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("restaurant_id", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("restaurant_name", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("promotion_type", "STRING"),
            bigquery.SchemaField("promotion_description", "STRING"),
            bigquery.SchemaField("discount_amount", "FLOAT"),
            bigquery.SchemaField("discount_percentage", "FLOAT"),
            bigquery.SchemaField("minimum_order", "FLOAT"),
            bigquery.SchemaField("valid_until", "TIMESTAMP"),
            bigquery.SchemaField("promotion_code", "STRING"),
            bigquery.SchemaField("scraped_at", "TIMESTAMP", mode="REQUIRED"),
        ]
    
    def process_item(self, item, spider):
        if not self.client:
            return item
        
        adapter = ItemAdapter(item)
        item_dict = dict(adapter)
        
        # Determine table based on item type
        if 'menu_category' in item_dict:
            table_id = 'menu_items'
        elif 'promotion_type' in item_dict:
            table_id = 'promotions'
        else:
            table_id = 'restaurants'
        
        # Convert scraped_at to timestamp
        if 'scraped_at' in item_dict and item_dict['scraped_at']:
            try:
                if isinstance(item_dict['scraped_at'], str):
                    dt = datetime.fromisoformat(item_dict['scraped_at'].replace('Z', '+00:00'))
                    item_dict['scraped_at'] = dt.isoformat()
            except Exception as e:
                logger.warning(f"Error parsing scraped_at: {e}")
        
        # Insert into BigQuery
        try:
            table_ref = self.dataset.table(table_id)
            errors = self.client.insert_rows_json(table_ref, [item_dict])
            if errors:
                logger.error(f"BigQuery insert errors: {errors}")
            else:
                logger.info(f"Successfully inserted item into {table_id}")
        except Exception as e:
            logger.error(f"Error inserting into BigQuery: {e}")
        
        return item



