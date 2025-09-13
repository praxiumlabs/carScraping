# backend/app/models.py
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float, Index
from sqlalchemy.sql import func
from .database import Base

class Listing(Base):
    __tablename__ = "listings"
    
    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(50), nullable=False)
    url = Column(String(500), unique=True, nullable=False)
    title = Column(String(500), nullable=False)
    price = Column(Integer, nullable=True)
    year = Column(Integer, nullable=True)
    make = Column(String(100), nullable=True)
    model = Column(String(100), nullable=True)
    mileage = Column(Integer, nullable=True)
    title_status = Column(String(50), nullable=True)
    location = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    images = Column(JSON, default=list)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Create indexes for common query fields
    __table_args__ = (
        Index('idx_price', 'price'),
        Index('idx_year', 'year'),
        Index('idx_mileage', 'mileage'),
        Index('idx_source', 'source'),
    )