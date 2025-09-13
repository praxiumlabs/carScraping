# backend/app/filters/dealership.py
import re
from typing import Dict, List, Optional

class DealershipDetector:
    """Detects and filters out dealership listings"""
    
    DEALERSHIP_KEYWORDS = [
        # Direct dealership indicators
        'dealer', 'dealership', 'motors', 'automotive', 'auto group',
        'car center', 'auto center', 'auto sales', 'car sales',
        
        # Financing and warranty terms
        'financing available', 'finance available', 'easy financing',
        'bad credit', 'no credit', 'credit approval', 'approved',
        'warranty available', 'extended warranty', 'certified pre-owned',
        'cpo', 'certified', 'carfax available', 'carfax certified',
        
        # Sales language
        'huge selection', 'large inventory', 'in stock', 'showroom',
        'sales team', 'sales department', 'ask for', 'call today',
        'visit us', 'come see us', 'stop by', 'conveniently located',
        'serving', 'proudly serving', 'family owned and operated',
        
        # Business indicators
        'llc', 'inc', 'corp', 'corporation', 'company',
        'business hours', 'open 7 days', 'monday-friday',
        'trade-ins welcome', 'we buy cars', 'cash for cars'
    ]
    
    DEALERSHIP_PATTERNS = [
        r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b.*\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',  # Multiple phone numbers
        r'www\.\w+\.(com|net|org|auto|cars)',  # Business websites
        r'[A-Z][a-z]+\s+(Motors|Automotive|Auto\s+Sales|Cars)',  # Business names
        r'(\$\d+\s+down|\$\d+/mo)',  # Payment terms
        r'stock\s*#\s*\w+',  # Stock numbers
        r'vin\s*:\s*\w{17}',  # Multiple VIN listings
    ]
    
    def __init__(self):
        self.keyword_pattern = re.compile(
            '|'.join(r'\b' + re.escape(kw) + r'\b' for kw in self.DEALERSHIP_KEYWORDS),
            re.IGNORECASE
        )
        self.compiled_patterns = [re.compile(p, re.IGNORECASE) for p in self.DEALERSHIP_PATTERNS]
    
    def is_dealership(self, listing_data: Dict) -> bool:
        """
        Determine if a listing is from a dealership
        
        Args:
            listing_data: Dictionary containing listing information
            
        Returns:
            True if detected as dealership, False otherwise
        """
        # Check title and description for keywords
        text_to_check = f"{listing_data.get('title', '')} {listing_data.get('description', '')}"
        
        # Check for keyword matches
        if self.keyword_pattern.search(text_to_check):
            return True
        
        # Check for pattern matches
        for pattern in self.compiled_patterns:
            if pattern.search(text_to_check):
                return True
        
        # Check for multiple listings from same seller (if we have that data)
        # This would require tracking seller information across listings
        
        return False
    
    def calculate_dealership_score(self, listing_data: Dict) -> float:
        """
        Calculate a confidence score for dealership detection
        
        Args:
            listing_data: Dictionary containing listing information
            
        Returns:
            Score between 0 and 1 indicating likelihood of being a dealership
        """
        score = 0.0
        text_to_check = f"{listing_data.get('title', '')} {listing_data.get('description', '')}"
        
        # Count keyword matches
        keyword_matches = len(self.keyword_pattern.findall(text_to_check))
        score += min(keyword_matches * 0.15, 0.5)
        
        # Check patterns
        for pattern in self.compiled_patterns:
            if pattern.search(text_to_check):
                score += 0.2
        
        # Price indicators (dealerships often have specific pricing)
        price = listing_data.get('price')
        if price and str(price).endswith('999'):
            score += 0.1
        
        return min(score, 1.0)
