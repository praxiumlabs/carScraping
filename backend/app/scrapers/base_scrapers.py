# backend/app/scrapers/base_scraper.py
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import logging
from fake_useragent import UserAgent
import time
import random

class BaseScraper(ABC):
    """Abstract base class for all scrapers"""
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.ua = UserAgent()
        
    @abstractmethod
    def scrape(self, **kwargs) -> List[Dict]:
        """
        Scrape listings from the source
        
        Returns:
            List of listing dictionaries
        """
        pass
    
    def get_random_user_agent(self) -> str:
        """Get a random user agent string"""
        return self.ua.random
    
    def random_delay(self, min_seconds: float = 1, max_seconds: float = 3):
        """Add random delay between requests"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def parse_price(self, price_text: str) -> Optional[int]:
        """Parse price from text"""
        if not price_text:
            return None
        
        # Remove common price indicators and clean
        price_text = price_text.lower().replace('$', '').replace(',', '')
        price_text = price_text.replace('obo', '').replace('firm', '').strip()
        
        try:
            return int(float(price_text))
        except (ValueError, TypeError):
            return None
    
    def parse_mileage(self, mileage_text: str) -> Optional[int]:
        """Parse mileage from text"""
        if not mileage_text:
            return None
        
        # Clean and extract number
        mileage_text = mileage_text.lower().replace(',', '').replace('k', '000')
        mileage_text = ''.join(filter(lambda x: x.isdigit(), mileage_text))
        
        try:
            return int(mileage_text)
        except (ValueError, TypeError):
            return None
    
    def parse_year(self, year_text: str) -> Optional[int]:
        """Parse year from text"""
        if not year_text:
            return None
        
        # Extract 4-digit year
        import re
        year_match = re.search(r'(19|20)\d{2}', str(year_text))
        if year_match:
            return int(year_match.group())
        
        return None