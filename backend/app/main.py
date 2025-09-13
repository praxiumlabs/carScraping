
# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import sys
from .config import settings
from .database import engine, Base
from .routes import router
from .scheduler import ScraperScheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Car Scraper API",
    description="API for scraping and serving car listings",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:8080", "file://"],  # React dev server and local file access
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)

# Initialize scheduler
scheduler = ScraperScheduler()

@app.on_event("startup")
async def startup_event():
    """Initialize database and start scheduler on startup"""
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")
    
    # Start scheduler
    scheduler.start()
    logger.info("Scheduler started")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    scheduler.stop()
    logger.info("Scheduler stopped")

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Car Scraper API",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    
    # Check for --init-db flag
    if "--init-db" in sys.argv:
        Base.metadata.create_all(bind=engine)
        print("Database initialized successfully")
        sys.exit(0)
    
    # Run the application
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )