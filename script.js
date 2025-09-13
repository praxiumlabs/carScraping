// Car Scraper Dashboard JavaScript
class CarDashboard {
    constructor() {
        this.apiBase = 'http://127.0.0.1:8000/api';
        this.currentView = 'grid';
        this.listings = [];
        this.filteredListings = [];
        
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.loadStats();
        this.loadListings();
    }
    
    bindEvents() {
        // Scrape buttons
        document.getElementById('scrapeBtn').addEventListener('click', () => this.scrapeNow());
        document.getElementById('addSampleBtn').addEventListener('click', () => this.addSampleData());
        
        // Filter inputs
        const filterInputs = [
            'searchInput', 'minPrice', 'maxPrice', 'minYear', 'maxYear', 
            'minMileage', 'maxMileage', 'titleStatus', 'sortBy'
        ];
        
        filterInputs.forEach(id => {
            document.getElementById(id).addEventListener('input', () => this.applyFilters());
        });
        
        // Clear filters
        document.getElementById('clearFiltersBtn').addEventListener('click', () => this.clearFilters());
        
        // View toggle
        document.getElementById('gridViewBtn').addEventListener('click', () => this.setView('grid'));
        document.getElementById('listViewBtn').addEventListener('click', () => this.setView('list'));
        
        // Modal
        document.getElementById('closeModal').addEventListener('click', () => this.closeModal());
        document.getElementById('carModal').addEventListener('click', (e) => {
            if (e.target.id === 'carModal') this.closeModal();
        });
    }
    
    async loadStats() {
        try {
            const response = await fetch(`${this.apiBase}/listings/stats`);
            const stats = await response.json();
            
            document.getElementById('totalListings').textContent = stats.total_listings || 0;
            document.getElementById('priceRange').textContent = 
                `$${stats.price_range?.min || 0} - $${stats.price_range?.max || 0}`;
            document.getElementById('yearRange').textContent = 
                `${stats.year_range?.min || 0} - ${stats.year_range?.max || 0}`;
            
            const sourceCount = Object.values(stats.by_source || {}).reduce((a, b) => a + b, 0);
            document.getElementById('sources').textContent = `${sourceCount} Sources`;
            
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    }
    
    async loadListings() {
        this.showLoading(true);
        
        try {
            const response = await fetch(`${this.apiBase}/listings`);
            this.listings = await response.json();
            this.applyFilters();
            this.loadStats();
        } catch (error) {
            console.error('Error loading listings:', error);
            this.showError('Failed to load listings. Please check if the backend is running.');
        } finally {
            this.showLoading(false);
        }
    }
    
    async scrapeNow() {
        const btn = document.getElementById('scrapeBtn');
        const originalText = btn.innerHTML;
        
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Scraping...';
        btn.disabled = true;
        
        try {
            const response = await fetch(`${this.apiBase}/scrape-now`, { method: 'POST' });
            const result = await response.json();
            
            if (response.ok) {
                this.showSuccess(`Successfully scraped ${result.total_count} listings!`);
                this.loadListings();
            } else {
                this.showError(result.detail || 'Scraping failed');
            }
        } catch (error) {
            console.error('Error scraping:', error);
            this.showError('Failed to scrape data. Please check if the backend is running.');
        } finally {
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    }
    
    async addSampleData() {
        const btn = document.getElementById('addSampleBtn');
        const originalText = btn.innerHTML;
        
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Adding...';
        btn.disabled = true;
        
        try {
            const response = await fetch(`${this.apiBase}/add-sample-data`, { method: 'POST' });
            const result = await response.json();
            
            if (response.ok) {
                this.showSuccess(result.message);
                this.loadListings();
            } else {
                this.showError(result.detail || 'Failed to add sample data');
            }
        } catch (error) {
            console.error('Error adding sample data:', error);
            this.showError('Failed to add sample data. Please check if the backend is running.');
        } finally {
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    }
    
    applyFilters() {
        const search = document.getElementById('searchInput').value.toLowerCase();
        const minPrice = parseInt(document.getElementById('minPrice').value) || 0;
        const maxPrice = parseInt(document.getElementById('maxPrice').value) || Infinity;
        const minYear = parseInt(document.getElementById('minYear').value) || 0;
        const maxYear = parseInt(document.getElementById('maxYear').value) || Infinity;
        const minMileage = parseInt(document.getElementById('minMileage').value) || 0;
        const maxMileage = parseInt(document.getElementById('maxMileage').value) || Infinity;
        const titleStatus = document.getElementById('titleStatus').value;
        const sortBy = document.getElementById('sortBy').value;
        
        this.filteredListings = this.listings.filter(listing => {
            const matchesSearch = !search || 
                listing.title.toLowerCase().includes(search) ||
                listing.description.toLowerCase().includes(search) ||
                listing.make.toLowerCase().includes(search) ||
                listing.model.toLowerCase().includes(search);
            
            const matchesPrice = listing.price >= minPrice && listing.price <= maxPrice;
            const matchesYear = listing.year >= minYear && listing.year <= maxYear;
            const matchesMileage = listing.mileage >= minMileage && listing.mileage <= maxMileage;
            const matchesTitleStatus = !titleStatus || listing.title_status === titleStatus;
            
            return matchesSearch && matchesPrice && matchesYear && matchesMileage && matchesTitleStatus;
        });
        
        // Sort
        this.filteredListings.sort((a, b) => {
            if (sortBy === 'price' || sortBy === 'year' || sortBy === 'mileage') {
                return b[sortBy] - a[sortBy];
            } else {
                return new Date(b.scraped_at) - new Date(a.scraped_at);
            }
        });
        
        this.renderListings();
    }
    
    clearFilters() {
        document.getElementById('searchInput').value = '';
        document.getElementById('minPrice').value = '';
        document.getElementById('maxPrice').value = '';
        document.getElementById('minYear').value = '';
        document.getElementById('maxYear').value = '';
        document.getElementById('minMileage').value = '';
        document.getElementById('maxMileage').value = '';
        document.getElementById('titleStatus').value = '';
        document.getElementById('sortBy').value = 'scraped_at';
        
        this.applyFilters();
    }
    
    setView(view) {
        this.currentView = view;
        
        const gridBtn = document.getElementById('gridViewBtn');
        const listBtn = document.getElementById('listViewBtn');
        const grid = document.getElementById('listingsGrid');
        
        if (view === 'grid') {
            gridBtn.classList.add('active');
            listBtn.classList.remove('active');
            grid.classList.remove('list-view');
        } else {
            listBtn.classList.add('active');
            gridBtn.classList.remove('active');
            grid.classList.add('list-view');
        }
    }
    
    renderListings() {
        const grid = document.getElementById('listingsGrid');
        const noResults = document.getElementById('noResults');
        const count = document.getElementById('listingsCount');
        
        count.textContent = `${this.filteredListings.length} listings found`;
        
        if (this.filteredListings.length === 0) {
            grid.style.display = 'none';
            noResults.style.display = 'block';
            return;
        }
        
        grid.style.display = 'grid';
        noResults.style.display = 'none';
        
        grid.innerHTML = this.filteredListings.map(listing => this.createCarCard(listing)).join('');
    }
    
    createCarCard(listing) {
        const date = new Date(listing.scraped_at).toLocaleDateString();
        
        return `
            <div class="car-card" onclick="dashboard.showCarDetails('${listing.url}')">
                <img src="${listing.images && listing.images[0] ? listing.images[0] : 'https://images.unsplash.com/photo-1558618044-c7c8934c4c0a?w=400&h=300&fit=crop&crop=center&auto=format&q=80'}" 
                     alt="${listing.title}" class="car-image" 
                     onerror="this.src='https://images.unsplash.com/photo-1558618044-c7c8934c4c0a?w=400&h=300&fit=crop&crop=center&auto=format&q=80'">
                <div class="car-content">
                    <div class="car-header">
                        <div>
                            <h3 class="car-title">${listing.title}</h3>
                            <div class="car-location">
                                <i class="fas fa-map-marker-alt"></i>
                                ${listing.location}
                            </div>
                        </div>
                        <div class="car-price">$${listing.price.toLocaleString()}</div>
                    </div>
                    
                    <div class="car-details">
                        <div class="car-detail">
                            <i class="fas fa-calendar"></i>
                            <span>${listing.year}</span>
                        </div>
                        <div class="car-detail">
                            <i class="fas fa-tachometer-alt"></i>
                            <span>${listing.mileage.toLocaleString()} mi</span>
                        </div>
                        <div class="car-detail">
                            <i class="fas fa-car"></i>
                            <span>${listing.make} ${listing.model}</span>
                        </div>
                        <div class="car-detail">
                            <i class="fas fa-file-alt"></i>
                            <span>${listing.title_status}</span>
                        </div>
                    </div>
                    
                    <p class="car-description">${listing.description}</p>
                    
                    <div class="car-footer">
                        <span class="car-source">${listing.source}</span>
                        <span class="car-date">${date}</span>
                    </div>
                </div>
            </div>
        `;
    }
    
    showCarDetails(url) {
        const listing = this.filteredListings.find(l => l.url === url);
        if (!listing) return;
        
        const modal = document.getElementById('carModal');
        const title = document.getElementById('modalTitle');
        const content = document.getElementById('modalContent');
        
        title.textContent = listing.title;
        
        const images = (listing.images && listing.images.length > 0) ? 
            listing.images.map(img => 
                `<img src="${img}" alt="${listing.title}" style="width: 100%; height: 200px; object-fit: cover; border-radius: 8px; margin-bottom: 10px;" onerror="this.src='https://images.unsplash.com/photo-1558618044-c7c8934c4c0a?w=400&h=300&fit=crop&crop=center&auto=format&q=80'">`
            ).join('') : 
            `<img src="https://images.unsplash.com/photo-1558618044-c7c8934c4c0a?w=400&h=300&fit=crop&crop=center&auto=format&q=80" alt="${listing.title}" style="width: 100%; height: 200px; object-fit: cover; border-radius: 8px; margin-bottom: 10px;">`;
        
        content.innerHTML = `
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 30px; margin-bottom: 20px;">
                <div>
                    <h3 style="color: #2c3e50; margin-bottom: 15px;">Images</h3>
                    <div style="max-height: 400px; overflow-y: auto;">
                        ${images}
                    </div>
                </div>
                <div>
                    <h3 style="color: #2c3e50; margin-bottom: 15px;">Details</h3>
                    <div style="display: grid; gap: 10px;">
                        <div style="display: flex; justify-content: space-between; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                            <strong>Price:</strong>
                            <span style="color: #28a745; font-weight: 700;">$${listing.price.toLocaleString()}</span>
                        </div>
                        <div style="display: flex; justify-content: space-between; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                            <strong>Year:</strong>
                            <span>${listing.year}</span>
                        </div>
                        <div style="display: flex; justify-content: space-between; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                            <strong>Make/Model:</strong>
                            <span>${listing.make} ${listing.model}</span>
                        </div>
                        <div style="display: flex; justify-content: space-between; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                            <strong>Mileage:</strong>
                            <span>${listing.mileage.toLocaleString()} miles</span>
                        </div>
                        <div style="display: flex; justify-content: space-between; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                            <strong>Title Status:</strong>
                            <span>${listing.title_status}</span>
                        </div>
                        <div style="display: flex; justify-content: space-between; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                            <strong>Location:</strong>
                            <span>${listing.location}</span>
                        </div>
                        <div style="display: flex; justify-content: space-between; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                            <strong>Source:</strong>
                            <span style="text-transform: uppercase; font-weight: 600;">${listing.source}</span>
                        </div>
                    </div>
                </div>
            </div>
            
            <div>
                <h3 style="color: #2c3e50; margin-bottom: 15px;">Description</h3>
                <p style="line-height: 1.6; color: #495057; background: #f8f9fa; padding: 15px; border-radius: 8px;">
                    ${listing.description}
                </p>
            </div>
            
            <div style="margin-top: 20px; text-align: center;">
                <a href="${listing.url}" target="_blank" class="btn btn-primary" style="text-decoration: none;">
                    <i class="fas fa-external-link-alt"></i> View Original Listing
                </a>
            </div>
        `;
        
        modal.style.display = 'block';
    }
    
    closeModal() {
        document.getElementById('carModal').style.display = 'none';
    }
    
    showLoading(show) {
        const spinner = document.getElementById('loadingSpinner');
        const grid = document.getElementById('listingsGrid');
        const noResults = document.getElementById('noResults');
        
        if (show) {
            spinner.style.display = 'block';
            grid.style.display = 'none';
            noResults.style.display = 'none';
        } else {
            spinner.style.display = 'none';
        }
    }
    
    showSuccess(message) {
        this.showNotification(message, 'success');
    }
    
    showError(message) {
        this.showNotification(message, 'error');
    }
    
    showNotification(message, type) {
        // Create notification element
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 8px;
            color: white;
            font-weight: 600;
            z-index: 10000;
            max-width: 400px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
            transform: translateX(100%);
            transition: transform 0.3s ease;
        `;
        
        if (type === 'success') {
            notification.style.background = 'linear-gradient(135deg, #28a745, #20c997)';
        } else {
            notification.style.background = 'linear-gradient(135deg, #dc3545, #fd7e14)';
        }
        
        notification.innerHTML = `
            <i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i>
            ${message}
        `;
        
        document.body.appendChild(notification);
        
        // Animate in
        setTimeout(() => {
            notification.style.transform = 'translateX(0)';
        }, 100);
        
        // Remove after 5 seconds
        setTimeout(() => {
            notification.style.transform = 'translateX(100%)';
            setTimeout(() => {
                document.body.removeChild(notification);
            }, 300);
        }, 5000);
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new CarDashboard();
});