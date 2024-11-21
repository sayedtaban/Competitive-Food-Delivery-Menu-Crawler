import scrapy
import json
import re
from urllib.parse import urlencode, urljoin
from food_delivery_crawler.items import RestaurantItem, MenuItem, PromotionItem
from scrapy_playwright.page import PageMethod


class DoorDashSpider(scrapy.Spider):
    name = 'doordash'
    allowed_domains = ['doordash.com']
    
    def __init__(self, city=None, zip_code=None, *args, **kwargs):
        super(DoorDashSpider, self).__init__(*args, **kwargs)
        self.city = city
        self.zip_code = zip_code
        
        if not city and not zip_code:
            raise ValueError("Either 'city' or 'zip_code' must be provided")
    
    def start_requests(self):
        """Start requests for DoorDash search"""
        base_url = "https://www.doordash.com/store"
        
        if self.zip_code:
            url = f"{base_url}?zip={self.zip_code}"
        else:
            url = f"{base_url}?city={self.city}"
        
        yield scrapy.Request(
            url=url,
            callback=self.parse_restaurant_list,
            meta={
                "playwright": True,
                "playwright_page_methods": [
                    PageMethod("wait_for_selector", "div[data-testid='store-card']", timeout=10000),
                ],
            }
        )
    
    def parse_restaurant_list(self, response):
        """Parse the list of restaurants"""
        # DoorDash uses React, so we need to extract data from script tags or API calls
        # Look for restaurant data in the page
        restaurant_cards = response.css('div[data-testid="store-card"]')
        
        if not restaurant_cards:
            # Try to find restaurant links in the page
            restaurant_links = response.css('a[href*="/store/"]::attr(href)').getall()
            for link in restaurant_links[:20]:  # Limit to first 20 restaurants
                full_url = urljoin(response.url, link)
                yield scrapy.Request(
                    url=full_url,
                    callback=self.parse_restaurant,
                    meta={"playwright": True}
                )
        else:
            for card in restaurant_cards:
                restaurant_url = card.css('a::attr(href)').get()
                if restaurant_url:
                    full_url = urljoin(response.url, restaurant_url)
                    yield scrapy.Request(
                        url=full_url,
                        callback=self.parse_restaurant,
                        meta={"playwright": True}
                    )
    
    def parse_restaurant(self, response):
        """Parse individual restaurant page"""
        # Extract restaurant information
        restaurant_data = self._extract_restaurant_data(response)
        
        if restaurant_data:
            # Yield restaurant item
            restaurant_item = RestaurantItem()
            restaurant_item['platform'] = 'doordash'
            restaurant_item['restaurant_id'] = restaurant_data.get('id', '')
            restaurant_item['restaurant_name'] = restaurant_data.get('name', '')
            restaurant_item['cuisine_type'] = restaurant_data.get('cuisine_type', '')
            restaurant_item['address'] = restaurant_data.get('address', '')
            restaurant_item['city'] = self.city or ''
            restaurant_item['zip_code'] = self.zip_code or ''
            restaurant_item['rating'] = restaurant_data.get('rating', 0)
            restaurant_item['review_count'] = restaurant_data.get('review_count', 0)
            restaurant_item['delivery_fee'] = restaurant_data.get('delivery_fee', 0)
            restaurant_item['minimum_order'] = restaurant_data.get('minimum_order', 0)
            restaurant_item['estimated_delivery_time'] = restaurant_data.get('delivery_time', '')
            restaurant_item['restaurant_url'] = response.url
            yield restaurant_item
            
            # Parse menu items
            menu_items = self._extract_menu_items(response, restaurant_data.get('id', ''), restaurant_data.get('name', ''))
            for item in menu_items:
                yield item
            
            # Parse promotions
            promotions = self._extract_promotions(response, restaurant_data.get('id', ''), restaurant_data.get('name', ''))
            for promo in promotions:
                yield promo
    
    def _extract_restaurant_data(self, response):
        """Extract restaurant data from page"""
        data = {}
        
        # Try to find JSON-LD or script tags with restaurant data
        script_tags = response.css('script[type="application/ld+json"]::text').getall()
        for script in script_tags:
            try:
                json_data = json.loads(script)
                if isinstance(json_data, dict) and json_data.get('@type') == 'Restaurant':
                    data['name'] = json_data.get('name', '')
                    data['address'] = json_data.get('address', {}).get('streetAddress', '')
                    data['rating'] = json_data.get('aggregateRating', {}).get('ratingValue', 0)
                    data['review_count'] = json_data.get('aggregateRating', {}).get('reviewCount', 0)
            except:
                pass
        
        # Extract from page content
        if not data.get('name'):
            data['name'] = response.css('h1::text').get() or response.css('title::text').get() or ''
        
        # Extract rating
        rating_text = response.css('[data-testid="rating"]::text').get() or ''
        if rating_text:
            try:
                data['rating'] = float(re.search(r'[\d.]+', rating_text).group())
            except:
                pass
        
        # Extract delivery fee
        delivery_fee_text = response.css('*::text').re(r'Delivery.*?(\$[\d.]+)')[0] if response.css('*::text').re(r'Delivery.*?(\$[\d.]+)') else ''
        if delivery_fee_text:
            try:
                data['delivery_fee'] = float(re.search(r'[\d.]+', delivery_fee_text).group())
            except:
                pass
        
        # Extract restaurant ID from URL
        match = re.search(r'/store/([^/]+)', response.url)
        if match:
            data['id'] = match.group(1)
        
        return data
    
    def _extract_menu_items(self, response, restaurant_id, restaurant_name):
        """Extract menu items from page"""
        items = []
        
        # Find menu sections
        menu_sections = response.css('[data-testid="menu-section"], .menu-section, [class*="MenuSection"]')
        
        for section in menu_sections:
            category = section.css('h2::text, h3::text, [class*="category"]::text').get() or 'Uncategorized'
            menu_items = section.css('[data-testid="menu-item"], .menu-item, [class*="MenuItem"]')
            
            for item in menu_items:
                menu_item = MenuItem()
                menu_item['platform'] = 'doordash'
                menu_item['restaurant_id'] = restaurant_id
                menu_item['restaurant_name'] = restaurant_name
                menu_item['menu_category'] = category.strip()
                menu_item['item_name'] = item.css('[data-testid="menu-item-name"]::text, h4::text').get() or ''
                menu_item['item_description'] = item.css('[data-testid="menu-item-description"]::text, p::text').get() or ''
                
                # Extract price
                price_text = item.css('[data-testid="menu-item-price"]::text, [class*="price"]::text').get() or ''
                if price_text:
                    price_match = re.search(r'[\d.]+', price_text)
                    if price_match:
                        try:
                            menu_item['price'] = float(price_match.group())
                        except:
                            pass
                
                menu_item['currency'] = 'USD'
                menu_item['scraped_at'] = None  # Will be set by pipeline
                items.append(menu_item)
        
        return items
    
    def _extract_promotions(self, response, restaurant_id, restaurant_name):
        """Extract promotional offers"""
        promotions = []
        
        # Look for promotion banners or offers
        promo_elements = response.css('[data-testid="promotion"], [class*="promo"], [class*="offer"]')
        
        for promo in promo_elements:
            promotion = PromotionItem()
            promotion['platform'] = 'doordash'
            promotion['restaurant_id'] = restaurant_id
            promotion['restaurant_name'] = restaurant_name
            promotion['promotion_description'] = promo.css('::text').get() or ''
            
            # Try to extract discount information
            promo_text = promotion['promotion_description'].lower()
            if '%' in promo_text or 'off' in promo_text:
                promotion['promotion_type'] = 'discount'
                # Try to extract percentage
                pct_match = re.search(r'(\d+)%', promo_text)
                if pct_match:
                    promotion['discount_percentage'] = float(pct_match.group(1))
            elif 'free delivery' in promo_text or 'free shipping' in promo_text:
                promotion['promotion_type'] = 'free_delivery'
            
            promotion['scraped_at'] = None
            promotions.append(promotion)
        
        return promotions


