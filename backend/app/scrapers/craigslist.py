
# backend/app/scrapers/craigslist.py
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import re
from datetime import datetime
from .base_scrapers import BaseScraper
from ..config import settings

class CraigslistScraper(BaseScraper):
    """Scraper for Craigslist car listings"""
    
    def __init__(self):
        super().__init__()
        # Use first city from the list for now
        city = settings.CRAIGSLIST_CITIES[0] if settings.CRAIGSLIST_CITIES else "sfbay"
        self.base_url = f"https://{city}.craigslist.org"
        self.search_url = f"{self.base_url}/search/cta"  # cars & trucks - all
        
    
    def scrape(self, max_pages: int = 2) -> List[Dict]:
        """
        Scrape Craigslist car listings
        
        Args:
            max_pages: Maximum number of pages to scrape
            
        Returns:
            List of listing dictionaries
        """
        all_listings = []
        
        try:
            # Try different search approaches
            search_urls = [
                f"{self.base_url}/search/cta",  # cars & trucks - all
                f"{self.base_url}/search/cto",  # cars & trucks - by owner
                f"{self.base_url}/search/cta?query=car",  # with query
            ]
            
            for search_url in search_urls:
                try:
                    headers = {
                        'User-Agent': self.get_random_user_agent(),
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                        'Accept-Language': 'en-US,en;q=0.5',
                        'Accept-Encoding': 'gzip, deflate',
                        'Connection': 'keep-alive',
                        'Upgrade-Insecure-Requests': '1',
                    }
                    
                    response = requests.get(search_url, headers=headers, timeout=30)
                    response.raise_for_status()
                    
                    soup = BeautifulSoup(response.content, 'html.parser')
                    listings = self._parse_listing_page(soup)
                    
                    if listings:
                        all_listings.extend(listings)
                        self.logger.info(f"Found {len(listings)} listings from {search_url}")
                        break
                    else:
                        self.logger.warning(f"No listings found from {search_url}")
                        
                except Exception as e:
                    self.logger.error(f"Error with {search_url}: {e}")
                    continue
                
                self.random_delay(3, 6)
                
        except Exception as e:
            self.logger.error(f"Error in main scrape loop: {e}")
        
        return all_listings
    
    def _parse_listing_page(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse listings from search results page"""
        listings = []
        
        # Try different selectors for Craigslist listings
        selectors = [
            'li.result-row',
            'li[data-pid]',
            '.result-row',
            'article.result-row',
            'div.result-row'
        ]
        
        for selector in selectors:
            results = soup.select(selector)
            if results:
                self.logger.info(f"Found {len(results)} listings with selector: {selector}")
                break
        
        if not results:
            # Fallback: look for any links that might be listings
            results = soup.find_all('a', href=True)
            results = [r for r in results if '/d/' in r.get('href', '')]
            self.logger.info(f"Fallback: Found {len(results)} potential listing links")
        
        for result in results[:20]:  # Limit to first 20 results
            try:
                listing = self._extract_listing_data(result)
                if listing:
                    listings.append(listing)
            except Exception as e:
                self.logger.error(f"Error parsing listing: {e}")
                continue
        
        return listings
    
    def _extract_listing_data(self, result) -> Optional[Dict]:
        """Extract data from a single listing result"""
        try:
            # Try different ways to find the link
            link = None
            link_selectors = [
                'a.result-title',
                'a[data-id]',
                'a[href*="/d/"]',
                'a'
            ]
            
            for selector in link_selectors:
                link = result.find('a', href=True)
                if link and '/d/' in link.get('href', ''):
                    break
            
            if not link:
                return None
            
            url = link.get('href')
            if not url.startswith('http'):
                url = self.base_url + url
            
            title = link.text.strip() if link.text else "No title"
            
            # Get price - try different selectors
            price = None
            price_selectors = [
                'span.result-price',
                '.result-price',
                'span[class*="price"]',
                '.price'
            ]
            
            for selector in price_selectors:
                price_elem = result.find('span', class_=lambda x: x and 'price' in x.lower())
                if price_elem:
                    price = self.parse_price(price_elem.text)
                    break
            
            # Get location
            location = None
            location_selectors = [
                'span.result-hood',
                '.result-hood',
                'span[class*="hood"]',
                '.location'
            ]
            
            for selector in location_selectors:
                hood_elem = result.find('span', class_=lambda x: x and 'hood' in x.lower())
                if hood_elem:
                    location = hood_elem.text.strip(' ()')
                    break
            
            # Parse title for year, make, model
            year, make, model = self._parse_vehicle_info(title)
            
            # Create basic listing without detailed scraping for now
            return {
                'source': 'craigslist',
                'url': url,
                'title': title,
                'price': price,
                'year': year,
                'make': make,
                'model': model,
                'mileage': None,
                'title_status': None,
                'location': location,
                'description': None,
                'images': []
            }
            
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
        
        try:
            headers = {'User-Agent': self.get_random_user_agent()}
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Get description
            body = soup.find('section', id='postingbody')
            if body:
                details['description'] = body.get_text(strip=True)
            
            # Get attributes
            attrs = soup.find_all('p', class_='attrgroup')
            for attr_group in attrs:
                spans = attr_group.find_all('span')
                for span in spans:
                    text = span.text.lower()
                    if 'odometer' in text:
                        details['mileage'] = self.parse_mileage(text)
                    elif 'title status' in text:
                        details['title_status'] = text.replace('title status:', '').strip()
            
            # Get images
            thumbs = soup.find_all('a', class_='thumb')
            for thumb in thumbs:
                img_url = thumb.get('href')
                if img_url:
                    details['images'].append(img_url)
            
        except Exception as e:
            self.logger.error(f"Error scraping details from {url}: {e}")
        
        return details
