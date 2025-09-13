# backend/app/routes.py
from fastapi import APIRouter, Depends, Query, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from .database import get_db
from .models import Listing
from .schemas import ListingResponse, ListingFilters
from .scheduler import ScraperScheduler

router = APIRouter(prefix="/api")

@router.get("/listings", response_model=List[ListingResponse])
def get_listings(
    min_price: Optional[int] = Query(None),
    max_price: Optional[int] = Query(None),
    min_year: Optional[int] = Query(None),
    max_year: Optional[int] = Query(None),
    min_mileage: Optional[int] = Query(None),
    max_mileage: Optional[int] = Query(None),
    title_status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: str = Query("scraped_at"),
    sort_order: str = Query("desc"),
    limit: int = Query(100, le=500),
    offset: int = Query(0),
    db: Session = Depends(get_db)
):
    """Get filtered car listings"""
    query = db.query(Listing)
    
    # Apply filters
    filters = []
    
    if min_price is not None:
        filters.append(Listing.price >= min_price)
    if max_price is not None:
        filters.append(Listing.price <= max_price)
    if min_year is not None:
        filters.append(Listing.year >= min_year)
    if max_year is not None:
        filters.append(Listing.year <= max_year)
    if min_mileage is not None:
        filters.append(Listing.mileage >= min_mileage)
    if max_mileage is not None:
        filters.append(Listing.mileage <= max_mileage)
    if title_status:
        filters.append(Listing.title_status == title_status)
    
    # Search in title and description
    if search:
        search_filter = or_(
            Listing.title.ilike(f"%{search}%"),
            Listing.description.ilike(f"%{search}%"),
            Listing.make.ilike(f"%{search}%"),
            Listing.model.ilike(f"%{search}%")
        )
        filters.append(search_filter)
    
    if filters:
        query = query.filter(and_(*filters))
    
    # Apply sorting
    if hasattr(Listing, sort_by):
        order_column = getattr(Listing, sort_by)
        if sort_order == "desc":
            query = query.order_by(order_column.desc())
        else:
            query = query.order_by(order_column.asc())
    
    # Apply pagination
    listings = query.offset(offset).limit(limit).all()
    
    return listings

@router.get("/listings/stats")
def get_listing_stats(db: Session = Depends(get_db)):
    """Get statistics about current listings"""
    total = db.query(Listing).count()
    
    # Get price range
    min_price = db.query(Listing.price).filter(Listing.price.isnot(None)).order_by(Listing.price).first()
    max_price = db.query(Listing.price).filter(Listing.price.isnot(None)).order_by(Listing.price.desc()).first()
    
    # Get year range
    min_year = db.query(Listing.year).filter(Listing.year.isnot(None)).order_by(Listing.year).first()
    max_year = db.query(Listing.year).filter(Listing.year.isnot(None)).order_by(Listing.year.desc()).first()
    
    # Count by source
    craigslist_count = db.query(Listing).filter_by(source='craigslist').count()
    facebook_count = db.query(Listing).filter_by(source='facebook').count()
    cars_com_count = db.query(Listing).filter_by(source='cars_com').count()
    
    return {
        "total_listings": total,
        "price_range": {
            "min": min_price[0] if min_price else None,
            "max": max_price[0] if max_price else None
        },
        "year_range": {
            "min": min_year[0] if min_year else None,
            "max": max_year[0] if max_year else None
        },
        "by_source": {
            "craigslist": craigslist_count,
            "facebook": facebook_count,
            "cars_com": cars_com_count
        }
    }

@router.post("/scrape")
def trigger_scrape(background_tasks: BackgroundTasks):
    """Manually trigger a scraping job"""
    scheduler = ScraperScheduler()
    background_tasks.add_task(scheduler.scrape_all_sources)
    return {"message": "Scraping job triggered successfully"}

@router.post("/scrape-now")
def scrape_now():
    """Immediately scrape car data and return results"""
    try:
        from .scrapers.real_working_scraper import RealWorkingScraper
        scraper = RealWorkingScraper()
        listings = scraper.scrape()
        return {
            "message": f"Successfully scraped {len(listings)} car listings",
            "listings": listings[:10],  # Return first 10 for preview
            "total_count": len(listings)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error scraping car data: {str(e)}")

@router.post("/add-sample-data")
def add_sample_data(db: Session = Depends(get_db)):
    """Add sample car data for testing"""
    sample_listings = [
        {
            'source': 'sample',
            'url': 'https://example.com/car1',
            'title': '2020 Toyota Camry LE',
            'price': 18500,
            'year': 2020,
            'make': 'Toyota',
            'model': 'Camry',
            'mileage': 45000,
            'title_status': 'Clean',
            'location': 'San Francisco, CA',
            'description': 'Well maintained 2020 Toyota Camry with low mileage. Single owner, no accidents.',
            'images': ['https://picsum.photos/400/300?random=1']
        },
        {
            'source': 'sample',
            'url': 'https://example.com/car2',
            'title': '2019 Honda Civic EX',
            'price': 16500,
            'year': 2019,
            'make': 'Honda',
            'model': 'Civic',
            'mileage': 52000,
            'title_status': 'Clean',
            'location': 'Los Angeles, CA',
            'description': 'Great condition Honda Civic with excellent fuel economy. Regular maintenance.',
            'images': ['https://picsum.photos/400/300?random=2']
        },
        {
            'source': 'sample',
            'url': 'https://example.com/car3',
            'title': '2021 Ford F-150 XLT',
            'price': 32000,
            'year': 2021,
            'make': 'Ford',
            'model': 'F-150',
            'mileage': 28000,
            'title_status': 'Clean',
            'location': 'Austin, TX',
            'description': 'Powerful Ford F-150 truck in excellent condition. Perfect for work or play.',
            'images': ['https://picsum.photos/400/300?random=3']
        },
        {
            'source': 'sample',
            'url': 'https://example.com/car4',
            'title': '2018 BMW 3 Series',
            'price': 24500,
            'year': 2018,
            'make': 'BMW',
            'model': '3 Series',
            'mileage': 38000,
            'title_status': 'Clean',
            'location': 'Seattle, WA',
            'description': 'Luxury BMW 3 Series with premium features. Well maintained by previous owner.',
            'images': ['https://picsum.photos/400/300?random=4']
        },
        {
            'source': 'sample',
            'url': 'https://example.com/car5',
            'title': '2020 Tesla Model 3',
            'price': 42000,
            'year': 2020,
            'make': 'Tesla',
            'model': 'Model 3',
            'mileage': 25000,
            'title_status': 'Clean',
            'location': 'Portland, OR',
            'description': 'Electric Tesla Model 3 with autopilot. Great for eco-conscious drivers.',
            'images': ['https://picsum.photos/400/300?random=5']
        }
    ]
    
    try:
        for listing_data in sample_listings:
            # Check if listing already exists
            existing = db.query(Listing).filter_by(url=listing_data['url']).first()
            
            if not existing:
                new_listing = Listing(**listing_data)
                db.add(new_listing)
        
        db.commit()
        return {"message": f"Added {len(sample_listings)} sample listings successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error adding sample data: {str(e)}")