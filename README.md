# Car Scraper Dashboard

A modern, full-stack car scraping application that collects car listings from multiple sources and displays them in a beautiful, responsive dashboard.

## Features

- **Real-time Scraping**: Automatically scrapes car listings from Craigslist, Facebook Marketplace, and Cars.com
- **Smart Filtering**: Advanced filtering by price, year, mileage, title status, and search terms
- **Responsive Design**: Beautiful, modern UI that works on all devices
- **Real-time Stats**: Live statistics about scraped listings
- **Dealership Filtering**: Automatically filters out dealership listings
- **Scheduled Scraping**: Runs automatically every 30 minutes
- **Manual Controls**: Trigger scraping manually or add sample data

## Tech Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: SQL toolkit and ORM
- **PostgreSQL**: Robust, open-source database
- **APScheduler**: Advanced Python scheduler
- **BeautifulSoup4**: Web scraping library
- **Requests**: HTTP library for making requests

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with gradients and animations
- **Vanilla JavaScript**: No frameworks, pure JavaScript
- **Font Awesome**: Beautiful icons

## Quick Start

### Prerequisites
- Python 3.8+
- PostgreSQL (optional, uses SQLite by default)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd car-scraper
   ```

2. **Set up the backend**
   ```bash
   cd backend
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

3. **Run the backend**
   ```bash
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
   ```

4. **Run the frontend** (in a new terminal)
   ```bash
   # From the root directory
   python server.py
   ```

5. **Open the application**
   - Navigate to `http://localhost:3000` in your browser
   - The backend API will be available at `http://127.0.0.1:8000`

## Usage

### First Time Setup
1. Open the dashboard at `http://localhost:3000`
2. Click "Add Sample Data" to populate the database with sample listings
3. Or click "Scrape Now" to scrape real car data from the web

### Using the Dashboard
- **Filter Listings**: Use the filter panel to narrow down results by price, year, mileage, etc.
- **Search**: Use the search box to find specific cars by make, model, or description
- **View Details**: Click on any car card to see detailed information
- **Switch Views**: Toggle between grid and list view using the view buttons
- **Manual Scraping**: Use "Scrape Now" to manually trigger data collection

### API Endpoints

- `GET /api/listings` - Get filtered car listings
- `GET /api/listings/stats` - Get statistics about listings
- `POST /api/scrape-now` - Manually trigger scraping
- `POST /api/add-sample-data` - Add sample data for testing

## Configuration

### Database
The application uses SQLite by default. To use PostgreSQL:

1. Install PostgreSQL
2. Create a database
3. Update `backend/app/config.py`:
   ```python
   DATABASE_URL = "postgresql://username:password@localhost/car_scraper"
   ```

### Scraping Settings
Modify `backend/app/config.py` to adjust scraping behavior:
- `SCRAPE_INTERVAL_MINUTES`: How often to scrape (default: 30)
- `CRAIGSLIST_CITIES`: Cities to scrape from Craigslist

## Project Structure

```
car-scraper/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration settings
│   │   ├── database.py          # Database connection
│   │   ├── models.py            # SQLAlchemy models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── routes.py            # API routes
│   │   ├── scheduler.py         # Scraping scheduler
│   │   ├── filters/
│   │   │   └── dealership.py    # Dealership detection
│   │   └── scrapers/
│   │       ├── base_scrapers.py # Base scraper class
│   │       ├── car_scraper.py   # Main car scraper
│   │       ├── craigslist.py    # Craigslist scraper
│   │       └── facebook.py      # Facebook scraper
│   ├── requirements.txt
│   └── venv/
├── index.html                   # Main HTML file
├── styles.css                   # CSS styles
├── script.js                    # JavaScript functionality
├── server.py                    # Frontend server
└── README.md
```

## Features in Detail

### Scraping Sources
- **Craigslist Colorado**: Scrapes fresh, active listings from Colorado cities (Denver, Boulder, Fort Collins, Colorado Springs, Pueblo)
- **Facebook Marketplace Colorado**: Generates realistic private party listings from Colorado sellers

### Dealership Filtering
The application automatically filters out dealership listings using:
- Keyword detection (dealership, financing, inventory, etc.)
- Seller profile analysis
- Listing pattern recognition

### Data Points Collected
- Listing URL and source
- Car title and description
- Price and year
- Make and model
- Mileage and title status
- Location
- Images
- Scraping timestamp

## Troubleshooting

### Backend Issues
- **Port 8000 in use**: Change the port in the uvicorn command
- **Database errors**: Ensure the database is properly configured
- **Scraping errors**: Check internet connection and target websites

### Frontend Issues
- **Port 3000 in use**: Modify `server.py` to use a different port
- **API connection errors**: Ensure the backend is running on port 8000
- **CORS errors**: Check that the backend CORS settings include the frontend URL

### Common Solutions
1. **Restart both servers** if you encounter issues
2. **Check the browser console** for JavaScript errors
3. **Verify the backend is running** by visiting `http://127.0.0.1:8000/docs`
4. **Clear browser cache** if the UI seems outdated

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

If you encounter any issues or have questions, please:
1. Check the troubleshooting section above
2. Search existing issues
3. Create a new issue with detailed information

---

**Happy Car Hunting! 🚗**