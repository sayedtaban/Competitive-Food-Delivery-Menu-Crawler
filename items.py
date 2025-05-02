import scrapy
from typing import Optional, List, Dict


class RestaurantItem(scrapy.Item):
    """Item for restaurant information"""
    platform = scrapy.Field()  # doordash, ubereats, grubhub
    restaurant_id = scrapy.Field()
    restaurant_name = scrapy.Field()
    cuisine_type = scrapy.Field()
    address = scrapy.Field()
    city = scrapy.Field()
    zip_code = scrapy.Field()
    rating = scrapy.Field()
    review_count = scrapy.Field()
    delivery_fee = scrapy.Field()
    minimum_order = scrapy.Field()
    estimated_delivery_time = scrapy.Field()
    restaurant_url = scrapy.Field()
    scraped_at = scrapy.Field()
    location = scrapy.Field()  # lat, lng


class MenuItem(scrapy.Item):
    """Item for menu item information"""
    platform = scrapy.Field()
    restaurant_id = scrapy.Field()
    restaurant_name = scrapy.Field()
    menu_category = scrapy.Field()
    item_name = scrapy.Field()
    item_description = scrapy.Field()
    price = scrapy.Field()
    currency = scrapy.Field()
    item_id = scrapy.Field()
    image_url = scrapy.Field()
    dietary_info = scrapy.Field()  # vegetarian, vegan, gluten-free, etc.
    availability = scrapy.Field()
    scraped_at = scrapy.Field()


class PromotionItem(scrapy.Item):
    """Item for promotional offers"""
    platform = scrapy.Field()
    restaurant_id = scrapy.Field()
    restaurant_name = scrapy.Field()
    promotion_type = scrapy.Field()  # discount, free_delivery, etc.
    promotion_description = scrapy.Field()
    discount_amount = scrapy.Field()
    discount_percentage = scrapy.Field()
    minimum_order = scrapy.Field()
    valid_until = scrapy.Field()
    promotion_code = scrapy.Field()
    scraped_at = scrapy.Field()



