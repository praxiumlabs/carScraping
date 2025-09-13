# backend/app/schemas.py
from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import datetime

class ListingBase(BaseModel):
    source: str
    url: str
    title: str
    price: Optional[int] = None
    year: Optional[int] = None
    make: Optional[str] = None
    model: Optional[str] = None
    mileage: Optional[int] = None
    title_status: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    images: List[str] = []

class ListingCreate(ListingBase):
    pass

class ListingResponse(ListingBase):
    id: int
    scraped_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ListingFilters(BaseModel):
    min_price: Optional[int] = None
    max_price: Optional[int] = None
    min_year: Optional[int] = None
    max_year: Optional[int] = None
    min_mileage: Optional[int] = None
    max_mileage: Optional[int] = None
    title_status: Optional[str] = None
    search: Optional[str] = None
    sort_by: Optional[str] = "scraped_at"
    sort_order: Optional[str] = "desc"
