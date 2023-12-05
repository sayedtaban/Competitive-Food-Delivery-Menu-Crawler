# Competitive Food Delivery Menu Crawler

A comprehensive Python-based web scraping solution for collecting competitive menu and promotional data from major food delivery platforms (DoorDash, UberEats, and Grubhub). This project uses Scrapy spiders with Playwright integration to handle dynamic JavaScript-rendered content and stores all collected data in Google BigQuery for analysis.

## Features

### **Multi-Platform Scraping**
- **DoorDash.com** - Restaurant menus, prices, ratings, and promotions
- **UberEats.com** - Full menu data with dynamic content handling
- **Grubhub.com** - Complete restaurant and menu information

### **Anti-Bot Protection**
- User agent rotation using `fake-useragent`
- Randomized request delays
- Browser automation headers to mimic real users
- Playwright-based headless browser for JavaScript-heavy sites
- Configurable throttling and concurrency limits

### **Playwright Integration**
- Handles dynamic JavaScript-rendered pages (especially UberEats)
- Waits for content to load before scraping
- Scrolls pages to trigger lazy-loaded content
- Configurable browser options for stealth mode

### **Google BigQuery Integration**
- Automatic schema creation for restaurants, menu items, and promotions
- Incremental data writes with validation
- Historical trend analysis support
- Structured data storage for competitive intelligence

### **Data Validation**
- Automatic data cleaning and normalization
- Price and rating extraction with error handling
- Required field validation
- Timestamp management

## Project Structure

```
Competitive-Food-Delivery-Menu-Crawler/
├── food_delivery_crawler/
│   ├── __init__.py
│   ├── items.py              # Scrapy item definitions
│   ├── middlewares.py        # Anti-bot and user agent rotation
│   ├── pipelines.py          # Validation and BigQuery pipelines
│   ├── settings.py           # Scrapy configuration
│   ├── utils.py              # Utility functions
│   └── spiders/
│       ├── __init__.py
│       ├── doordash_spider.py
│       ├── ubereats_spider.py
│       └── grubhub_spider.py
├── scrapy.cfg                # Scrapy project config
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Installation

### Prerequisites
- Python 3.8 or higher
- Google Cloud account with BigQuery enabled
- Google Cloud credentials JSON file

### Step 1: Clone and Setup

```bash
# Navigate to project directory
cd Competitive-Food-Delivery-Menu-Crawler

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Step 2: Configure Google BigQuery

1. Create a Google Cloud project (if you don't have one)
2. Enable BigQuery API
3. Create a service account and download credentials JSON
4. Set up environment variables:

```bash
# Copy example env file
cp env.example .env

# Edit .env file with your credentials
BIGQUERY_PROJECT_ID=your-project-id
BIGQUERY_DATASET_ID=food_delivery_data
GOOGLE_APPLICATION_CREDENTIALS=path/to/credentials.json
```

Alternatively, you can authenticate using:
```bash
gcloud auth application-default login
```

## Usage

### Basic Usage

Scrape restaurants by city:
```bash
scrapy crawl doordash -a city="New York"
scrapy crawl ubereats -a city="Los Angeles"
scrapy crawl grubhub -a city="Chicago"
```

Scrape restaurants by zip code:
```bash
scrapy crawl doordash -a zip_code="10001"
scrapy crawl ubereats -a zip_code="90210"
scrapy crawl grubhub -a zip_code="60601"
```

### Advanced Usage

Run all spiders for a location:
```bash
# Create a script to run all spiders
python run_all_spiders.py --city "New York"
# or
python run_all_spiders.py --zip_code "10001"
```

Save output to JSON (for testing without BigQuery):
```bash
scrapy crawl doordash -a city="New York" -o output.json
```

### Configuration Options

Edit `food_delivery_crawler/settings.py` to customize:
- Download delays and throttling
- Concurrent requests
- Retry settings
- Playwright browser options
- BigQuery table names

## Workflow

### 1. **Initialization**
   - Spiders receive city or zip code parameter
   - Playwright browser launches in headless mode
   - Anti-bot middleware applies headers and delays

### 2. **Restaurant Discovery**
   - Spiders navigate to platform search pages
   - Extract restaurant links from search results
   - Filter duplicates and limit to first N restaurants

### 3. **Data Extraction**
   For each restaurant:
   - **Restaurant Data**: Name, address, rating, delivery fee, etc.
   - **Menu Items**: Category, name, description, price
   - **Promotions**: Discounts, free delivery offers, codes

### 4. **Data Processing**
   - Validation pipeline cleans and normalizes data
   - Prices and ratings converted to numeric types
   - Timestamps added automatically

### 5. **BigQuery Storage**
   - Data inserted into appropriate tables:
     - `restaurants` - Restaurant information
     - `menu_items` - Menu item details
     - `promotions` - Promotional offers
   - Automatic schema creation on first run
   - Incremental writes for historical tracking

## Special Features

### 🎯 **Smart Content Detection**
- Automatically waits for dynamic content to load
- Handles lazy-loaded menus and images
- Extracts data from JSON-LD structured data when available

### 🔄 **Error Handling**
- Automatic retries for failed requests
- Graceful handling of missing data fields
- Logging for debugging and monitoring

### 📈 **Scalability**
- Configurable concurrency limits
- Rate limiting to avoid platform blocking
- Efficient data storage in BigQuery

### 🛠️ **Extensibility**
- Easy to add new platforms (create new spider)
- Modular pipeline system
- Configurable via settings and environment variables

## BigQuery Schema

### Restaurants Table
- `platform` (STRING) - doordash, ubereats, or grubhub
- `restaurant_id` (STRING) - Unique restaurant identifier
- `restaurant_name` (STRING) - Restaurant name
- `cuisine_type` (STRING) - Type of cuisine
- `address` (STRING) - Full address
- `city` (STRING) - City name
- `zip_code` (STRING) - ZIP code
- `rating` (FLOAT) - Average rating
- `review_count` (INTEGER) - Number of reviews
- `delivery_fee` (FLOAT) - Delivery fee amount
- `minimum_order` (FLOAT) - Minimum order amount
- `estimated_delivery_time` (STRING) - Delivery time estimate
- `restaurant_url` (STRING) - Restaurant page URL
- `scraped_at` (TIMESTAMP) - When data was collected
- `location` (GEOGRAPHY) - Geographic coordinates

### Menu Items Table
- `platform` (STRING)
- `restaurant_id` (STRING)
- `restaurant_name` (STRING)
- `menu_category` (STRING) - Menu section/category
- `item_name` (STRING) - Menu item name
- `item_description` (STRING) - Item description
- `price` (FLOAT) - Item price
- `currency` (STRING) - Currency code (USD)
- `item_id` (STRING) - Unique item identifier
- `image_url` (STRING) - Item image URL
- `dietary_info` (STRING) - Dietary restrictions
- `availability` (BOOLEAN) - Item availability
- `scraped_at` (TIMESTAMP)

### Promotions Table
- `platform` (STRING)
- `restaurant_id` (STRING)
- `restaurant_name` (STRING)
- `promotion_type` (STRING) - discount, free_delivery, etc.
- `promotion_description` (STRING) - Full description
- `discount_amount` (FLOAT) - Fixed discount amount
- `discount_percentage` (FLOAT) - Percentage discount
- `minimum_order` (FLOAT) - Minimum order for promotion
- `valid_until` (TIMESTAMP) - Promotion expiration
- `promotion_code` (STRING) - Promo code if available
- `scraped_at` (TIMESTAMP)

## Querying BigQuery Data

Example queries for competitive analysis:

```sql
-- Compare average prices across platforms
SELECT 
  platform,
  AVG(price) as avg_price,
  COUNT(*) as item_count
FROM `your-project.food_delivery_data.menu_items`
WHERE scraped_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY platform;

-- Find restaurants with promotions
SELECT 
  platform,
  restaurant_name,
  promotion_type,
  discount_percentage
FROM `your-project.food_delivery_data.promotions`
WHERE scraped_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 DAY)
ORDER BY discount_percentage DESC;

-- Compare delivery fees
SELECT 
  platform,
  AVG(delivery_fee) as avg_delivery_fee,
  MIN(delivery_fee) as min_fee,
  MAX(delivery_fee) as max_fee
FROM `your-project.food_delivery_data.restaurants`
GROUP BY platform;
```

## Troubleshooting

### Playwright Issues
If Playwright browsers aren't installed:
```bash
playwright install chromium
```

### BigQuery Authentication
If you get authentication errors:
1. Check that `GOOGLE_APPLICATION_CREDENTIALS` points to valid JSON file
2. Or run `gcloud auth application-default login`
3. Verify BigQuery API is enabled in your project

### Rate Limiting
If you're getting blocked:
- Increase `DOWNLOAD_DELAY` in settings.py
- Reduce `CONCURRENT_REQUESTS`
- Add more random delays in middlewares

### Missing Data
Some platforms may change their HTML structure. Check:
- Selectors in spider files may need updating
- Playwright wait times may need adjustment
- Check logs for extraction errors

## Legal and Ethical Considerations

⚠️ **Important**: 
- Always respect robots.txt and terms of service
- Use reasonable delays between requests
- Don't overload servers with excessive requests
- Consider using official APIs when available
- This tool is for research and competitive analysis purposes

## Contributing

To add a new platform:
1. Create a new spider in `food_delivery_crawler/spiders/`
2. Inherit from `scrapy.Spider`
3. Implement `start_requests()` and parsing methods
4. Use Playwright meta for dynamic content
5. Yield items matching the defined schemas

## License

This project is provided as-is for educational and research purposes.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review Scrapy and Playwright documentation
3. Check BigQuery setup and credentials

---

**Built with**: Scrapy, Playwright, Google BigQuery, Python

