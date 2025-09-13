# backend/app/scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import logging
from typing import List, Dict
from datetime import datetime
from .scrapers.real_working_scraper import RealWorkingScraper
from .filters.dealership import DealershipDetector
from .database import SessionLocal
from .models import Listing
from .config import settings

logger = logging.getLogger(__name__)

class ScraperScheduler:
    """Manages scheduled scraping tasks"""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.car_scraper = RealWorkingScraper()
        self.dealership_detector = DealershipDetector()
    
    def scrape_all_sources(self):
        """Run all scrapers and save results to database"""
        logger.info(f"Starting scheduled scrape at {datetime.now()}")
        
        try:
            logger.info("Scraping car listings...")
            listings = self.car_scraper.scrape()
            logger.info(f"Found {len(listings)} car listings")
            
            # Filter out dealerships
            filtered_listings = self._filter_dealerships(listings)
            logger.info(f"Filtered to {len(filtered_listings)} non-dealership listings")
            
            # Save to database
            self._save_listings(filtered_listings)
            
        except Exception as e:
            logger.error(f"Error during scraping: {e}")
        
        logger.info(f"Scraping completed at {datetime.now()}")
    
    def _filter_dealerships(self, listings: List[Dict]) -> List[Dict]:
        """Filter out dealership listings"""
        filtered = []
        
        for listing in listings:
            if not self.dealership_detector.is_dealership(listing):
                filtered.append(listing)
            else:
                logger.debug(f"Filtered out dealership listing: {listing.get('title')}")
        
        return filtered
    
    def _save_listings(self, listings: List[Dict]):
        """Save listings to database, avoiding duplicates"""
        db = SessionLocal()
        
        try:
            for listing_data in listings:
                # Check if listing already exists
                existing = db.query(Listing).filter_by(url=listing_data['url']).first()
                
                if existing:
                    # Update existing listing
                    for key, value in listing_data.items():
                        setattr(existing, key, value)
                    existing.updated_at = datetime.now()
                else:
                    # Create new listing
                    new_listing = Listing(**listing_data)
                    db.add(new_listing)
            
            db.commit()
            logger.info(f"Saved {len(listings)} listings to database")
            
        except Exception as e:
            logger.error(f"Error saving listings to database: {e}")
            db.rollback()
        finally:
            db.close()
    
    def start(self):
        """Start the scheduler"""
        # Schedule regular scraping
        self.scheduler.add_job(
            func=self.scrape_all_sources,
            trigger=IntervalTrigger(minutes=settings.SCRAPE_INTERVAL_MINUTES),
            id='scrape_job',
            name='Scrape car listings',
            replace_existing=True
        )
        
        # Run initial scrape
        self.scheduler.add_job(
            func=self.scrape_all_sources,
            id='initial_scrape',
            name='Initial scrape on startup'
        )
        
        self.scheduler.start()
        logger.info(f"Scheduler started - will scrape every {settings.SCRAPE_INTERVAL_MINUTES} minutes")
    
    def stop(self):
        """Stop the scheduler"""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")