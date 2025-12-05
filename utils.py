"""
Utility functions for the food delivery crawler
"""
import random
import time
from typing import Dict, Any


def random_delay(min_seconds=1, max_seconds=3):
    """Add random delay to avoid rate limiting"""
    time.sleep(random.uniform(min_seconds, max_seconds))


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    if not text:
        return ''
    return ' '.join(text.split())


def extract_price(price_text: str) -> float:
    """Extract numeric price from text"""
    import re
    if not price_text:
        return 0.0
    
    # Remove currency symbols and whitespace
    cleaned = price_text.replace('$', '').replace(',', '').strip()
    match = re.search(r'[\d.]+', cleaned)
    if match:
        try:
            return float(match.group())
        except ValueError:
            return 0.0
    return 0.0


def extract_rating(rating_text: str) -> float:
    """Extract numeric rating from text"""
    import re
    if not rating_text:
        return 0.0
    
    match = re.search(r'[\d.]+', rating_text)
    if match:
        try:
            rating = float(match.group())
            # Normalize to 0-5 scale if needed
            if rating > 5:
                rating = rating / 2  # Assume it's out of 10
            return rating
        except ValueError:
            return 0.0
    return 0.0


def validate_item(item: Dict[str, Any]) -> bool:
    """Validate that item has required fields"""
    required_fields = ['platform', 'scraped_at']
    
    for field in required_fields:
        if field not in item or not item[field]:
            return False
    
    return True



