# backend/app/config.py
from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    DATABASE_URL: str = "sqlite:///./car_scraper.db"
    
    # Scraping settings
    SCRAPE_INTERVAL_MINUTES: int = 30
    REQUEST_DELAY_MIN: float = 1.0
    REQUEST_DELAY_MAX: float = 3.0
    
    # User agents
    USER_AGENTS: list = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:89.0) Gecko/20100101 Firefox/89.0"
    ]
    
    # Craigslist settings
    CRAIGSLIST_BASE_URL: str = "https://craigslist.org"
    CRAIGSLIST_CITIES: list = [
        "sfbay", "seattle", "portland", "losangeles", "sandiego",
        "phoenix", "denver", "chicago", "boston", "newyork"
    ]
    
    # Facebook settings
    FACEBOOK_BASE_URL: str = "https://www.facebook.com/marketplace"
    FACEBOOK_LOCATIONS: list = [
        "San Francisco Bay Area", "Seattle", "Portland", "Los Angeles", "San Diego",
        "Phoenix", "Denver", "Chicago", "Boston", "New York"
    ]
    
    # Dealership filter settings
    DEALERSHIP_KEYWORDS: list = [
        "dealership", "dealer", "financing", "inventory", "call us",
        "visit us", "showroom", "sales", "trade-in", "warranty",
        "certified", "pre-owned", "used cars", "auto sales"
    ]
    
    # API settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Create settings instance
settings = Settings()
