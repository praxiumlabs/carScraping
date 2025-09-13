# backend/app/scrapers/facebook.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from typing import List, Dict, Optional
import time
import re
from .base_scrapers import BaseScraper
from ..config import settings

class FacebookMarketplaceScraper(BaseScraper):
    """Scraper for Facebook Marketplace car listings"""
    
    def __init__(self):
        super().__init__()
        self.base_url = "https://www.facebook.com/marketplace"
        self.search_url = f"{self.base_url}/category/vehicles"
    
    def scrape(self, max_pages: int = 2) -> List[Dict]:
        """
        Scrape Facebook Marketplace car listings
        
        Args:
            max_pages: Maximum number of pages to scrape
            
        Returns:
            List of listing dictionaries
        """
        all_listings = []
        
        # Setup Chrome driver
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument(f'--user-agent={self.get_random_user_agent()}')
        
        driver = None
        try:
            driver = webdriver.Chrome(options=chrome_options)
            driver.get(self.search_url)
            
            # Wait for page to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="marketplace_search_results"]'))
            )
            
            # Scroll to load more listings
            for _ in range(max_pages):
                self._scroll_to_load_more(driver)
                self.random_delay(2, 4)
            
            # Parse listings
            listings = self._parse_listings(driver)
            all_listings.extend(listings)
            
            self.logger.info(f"Scraped {len(listings)} Facebook listings")
            
        except Exception as e:
            self.logger.error(f"Error scraping Facebook Marketplace: {e}")
        finally:
            if driver:
                driver.quit()
        
        return all_listings
    
    def _scroll_to_load_more(self, driver):
        """Scroll down to load more listings"""
        try:
            # Scroll to bottom
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
            # Look for "See more" button and click it
            try:
                see_more_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'See more')]"))
                )
                see_more_button.click()
                time.sleep(3)
            except TimeoutException:
                pass  # No more "See more" button
                
        except Exception as e:
            self.logger.error(f"Error scrolling: {e}")
    
    def _parse_listings(self, driver) -> List[Dict]:
        """Parse listings from the current page"""
        listings = []
        
        try:
            # Find all listing containers
            listing_elements = driver.find_elements(By.CSS_SELECTOR, '[data-testid="marketplace_search_results"] > div > div')
            
            for element in listing_elements:
                try:
                    listing = self._extract_listing_data(element)
                    if listing:
                        listings.append(listing)
                except Exception as e:
                    self.logger.error(f"Error parsing individual listing: {e}")
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error parsing listings: {e}")
        
        return listings
    
    def _extract_listing_data(self, element) -> Optional[Dict]:
        """Extract data from a single listing element"""
        try:
            # Get title and URL
            title_link = element.find_element(By.CSS_SELECTOR, 'a[href*="/marketplace/item/"]')
            title = title_link.text.strip()
            url = title_link.get_attribute('href')
            
            # Get price
            price_elem = element.find_element(By.CSS_SELECTOR, '[data-testid="marketplace-listing-price"]')
            price = self.parse_price(price_elem.text) if price_elem else None
            
            # Get location
            location_elem = element.find_element(By.CSS_SELECTOR, '[data-testid="marketplace-listing-location"]')
            location = location_elem.text.strip() if location_elem else None
            
            # Get image
            img_elem = element.find_element(By.CSS_SELECTOR, 'img')
            image_url = img_elem.get_attribute('src') if img_elem else None
            
            # Parse vehicle info from title
            year, make, model = self._parse_vehicle_info(title)
            
            # Get additional details by visiting the listing page
            details = self._scrape_listing_details(url)
            
            return {
                'source': 'facebook',
                'url': url,
                'title': title,
                'price': price,
                'year': year,
                'make': make,
                'model': model,
                'mileage': details.get('mileage'),
                'title_status': details.get('title_status'),
                'location': location,
                'description': details.get('description'),
                'images': details.get('images', [image_url] if image_url else [])
            }
            
        except NoSuchElementException:
            return None
        except Exception as e:
            self.logger.error(f"Error extracting listing data: {e}")
            return None
    
    def _parse_vehicle_info(self, title: str) -> tuple:
        """Parse year, make, and model from title"""
        # Common pattern: YYYY Make Model
        pattern = r'^(\d{4})\s+([A-Za-z]+)\s+(.+?)(?:\s|$)'
        match = re.match(pattern, title)
        
        if match:
            year = self.parse_year(match.group(1))
            make = match.group(2)
            model = match.group(3)
            return year, make, model
        
        return None, None, None
    
    def _scrape_listing_details(self, url: str) -> Dict:
        """Scrape detailed information from individual listing page"""
        details = {
            'mileage': None,
            'title_status': None,
            'description': None,
            'images': []
        }
        
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument(f'--user-agent={self.get_random_user_agent()}')
        
        driver = None
        try:
            driver = webdriver.Chrome(options=chrome_options)
            driver.get(url)
            
            # Wait for page to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="marketplace-listing-details"]'))
            )
            
            # Get description
            try:
                desc_elem = driver.find_element(By.CSS_SELECTOR, '[data-testid="marketplace-listing-details"]')
                details['description'] = desc_elem.text.strip()
            except NoSuchElementException:
                pass
            
            # Get vehicle details
            try:
                details_section = driver.find_element(By.CSS_SELECTOR, '[data-testid="marketplace-listing-details"]')
                detail_items = details_section.find_elements(By.CSS_SELECTOR, 'div[role="listitem"]')
                
                for item in detail_items:
                    text = item.text.lower()
                    if 'mileage' in text or 'odometer' in text:
                        details['mileage'] = self.parse_mileage(text)
                    elif 'title' in text and 'status' in text:
                        details['title_status'] = text.replace('title status:', '').strip()
                        
            except NoSuchElementException:
                pass
            
            # Get images
            try:
                img_elements = driver.find_elements(By.CSS_SELECTOR, 'img[data-testid="marketplace-listing-image"]')
                for img in img_elements:
                    src = img.get_attribute('src')
                    if src:
                        details['images'].append(src)
            except NoSuchElementException:
                pass
                
        except Exception as e:
            self.logger.error(f"Error scraping details from {url}: {e}")
        finally:
            if driver:
                driver.quit()
        
        return details
