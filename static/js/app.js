// ParkPal JavaScript functionality

// Global variables
let autoRefreshInterval;
let lastUpdateTime = null;

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing ParkPal app...');
    initializeApp();
});

function initializeApp() {
    console.log('Initializing ParkPal app...');
    
    // Set up auto-refresh for status updates
    setupAutoRefresh();
    
    // Add event listeners for interactive elements
    setupEventListeners();
    
    // Initialize tooltips if Bootstrap is available
    if (typeof bootstrap !== 'undefined') {
        var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
    
    // Initialize relative time updates
    // console.log('Calling initializeRelativeTimes...');
    initializeRelativeTimes();
    
    // Test function to verify JavaScript is working
    console.log('ParkPal app initialized successfully!');
}

function setupAutoRefresh() {
    // Auto-refresh every 30 seconds on pages that show status
    if (window.location.pathname === '/' || window.location.pathname === '/history') {
        autoRefreshInterval = setInterval(refreshStatus, 30000);
    }
}

function setupEventListeners() {
    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', validateForm);
    });
    
    // Real-time dog count updates
    const dogCountInput = document.getElementById('dog_count');
    if (dogCountInput) {
        dogCountInput.addEventListener('input', updateDogCountDisplay);
    }
    
    // Friendliness level indicators
    const friendlinessRadios = document.querySelectorAll('input[name="friendliness"]');
    friendlinessRadios.forEach(radio => {
        radio.addEventListener('change', updateFriendlinessIndicator);
    });

    // const isOccupiedRadio = document.getElementById("occupied");
    const isOccupiedRadios = document.querySelectorAll('.form-check-input[name="is_occupied"]')
    if (isOccupiedRadios) {
        isOccupiedRadios.forEach(radio => radio.addEventListener('change', () => setDogCountZero(radio)));
    }
}

function validateForm(event) {
    const form = event.target;
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
        }
    });
    
    if (!isValid) {
        event.preventDefault();
        showAlert('Please fill in all required fields.', 'danger');
    }
}

function updateDogCountDisplay() {
    const input = document.getElementById('dog_count');
    const value = parseInt(input.value) || 0;
    
    // Update any display elements that show dog count
    const dogCountDisplays = document.querySelectorAll('.dog-count-display');
    dogCountDisplays.forEach(display => {
        display.textContent = value;
    });
}

function updateFriendlinessIndicator() {
    const selectedRadio = document.querySelector('input[name="friendliness"]:checked');
    if (selectedRadio) {
        const indicator = document.getElementById('friendliness-indicator');
        if (indicator) {
            indicator.className = `badge bg-${getFriendlinessClass(selectedRadio.value)}`;
            indicator.textContent = selectedRadio.value;
        }
    }
}

function getFriendlinessClass(friendliness) {
    const classes = {
        'Friendly': 'success',
        'Shy': 'warning',
        'Aggressive': 'danger',
        'Unknown': 'secondary'
    };
    return classes[friendliness] || 'secondary';
}

function refreshStatus() {
    // Show loading indicator
    const statusElements = document.querySelectorAll('.status-indicator');
    statusElements.forEach(element => {
        element.innerHTML = '<div class="loading"></div>';
    });
    
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            updateStatusDisplay(data);
            lastUpdateTime = new Date();
        })
        .catch(error => {
            console.error('Error refreshing status:', error);
            showAlert('Failed to refresh status. Please try again.', 'warning');
        });
}

function updateStatusDisplay(data) {
    // Update status indicators on the page
    const statusElements = document.querySelectorAll('.park-status');
    statusElements.forEach(element => {
        if (data.park_status) {
            const status = data.park_status;
            element.innerHTML = `
                <div class="d-flex align-items-center">
                    <i class="fas fa-circle text-${status.status_class}" style="font-size: 1.5rem;"></i>
                    <span class="ms-2">${status.status_text}</span>
                </div>
            `;
        }
    });
    
    // Update last updated time
    const timeElements = document.querySelectorAll('.last-updated');
    timeElements.forEach(element => {
        if (data.last_updated) {
            element.textContent = new Date(data.last_updated).toLocaleString();
        }
    });
}

function showAlert(message, type = 'info') {
    const alertContainer = document.createElement('div');
    alertContainer.className = `alert alert-${type} alert-dismissible fade show`;
    alertContainer.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const mainContainer = document.querySelector('main .container');
    if (mainContainer) {
        mainContainer.insertBefore(alertContainer, mainContainer.firstChild);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (alertContainer.parentNode) {
                alertContainer.remove();
            }
        }, 5000);
    }
}

// Update relative time display with visual indicators
function updateRelativeTimes() {
    // console.log('=== updateRelativeTimes called ===');
    const timeElements = document.querySelectorAll('.relative-time');
    // console.log('Found', timeElements.length, 'time elements');
    
    if (timeElements.length === 0) {
        // console.log('No time elements found!');
        return;
    }
    
    timeElements.forEach((element, index) => {
        // console.log(`Processing element ${index}:`, element);
        const timestamp = element.getAttribute('data-timestamp');
        // console.log(`Element ${index}: timestamp =`, timestamp);
        
        if (!timestamp) {
            // console.log(`Element ${index}: no timestamp found`);
            element.textContent = 'No timestamp';
            return;
        }
        
        try {
            // Parse the timestamp
            const date = new Date(timestamp);
            // console.log(`Element ${index}: parsed date =`, date);
            
            // Check if date is valid
            if (isNaN(date.getTime())) {
                // console.error(`Element ${index}: Invalid date parsed from timestamp:`, timestamp);
                element.textContent = 'Invalid timestamp';
                return;
            }
            
            const now = new Date();
            const diffMs = now - date;
            const diffMins = Math.floor(diffMs / 60000);
            
            // console.log(`Element ${index}: now =`, now);
            // console.log(`Element ${index}: diffMs =`, diffMs, 'diffMins =', diffMins);
            
            let relativeTime;
            
            if (diffMs < 60000) { // Less than 1 minute
                relativeTime = 'Just now';
            } else if (diffMins < 5) {
                relativeTime = `${diffMins} minute${diffMins !== 1 ? 's' : ''} ago`;
            } else if (diffMins < 30) {
                relativeTime = `${diffMins} minute${diffMins !== 1 ? 's' : ''} ago`;
            } else if (diffMins < 60) {
                relativeTime = `${diffMins} minute${diffMins !== 1 ? 's' : ''} ago`;
            } else {
                const diffHours = Math.floor(diffMs / 3600000);
                relativeTime = `${diffHours} hour${diffHours !== 1 ? 's' : ''} ago`;
            }
            
            // console.log(`Element ${index}: setting text to "${relativeTime}"`);
            element.textContent = relativeTime;
            
        } catch (error) {
            // console.error(`Error processing element ${index}:`, error);
            element.textContent = 'Error calculating time';
        }
    });
    
    // console.log('=== updateRelativeTimes completed ===');
}

function initializeRelativeTimes() {
    // console.log('Initializing relative times...');
    
    // Update debug info
    const debugElement = document.getElementById('debug-info');
    const timeDebugElement = document.getElementById('time-debug');
    
    if (debugElement) {
        debugElement.textContent = 'Debug: Initializing relative times...';
    }
    
    if (timeDebugElement) {
        timeDebugElement.textContent = 'Debug: Current time is ' + new Date().toLocaleString();
    }
    
    // Call updateRelativeTimes immediately
    // console.log('Calling updateRelativeTimes immediately...');
    updateRelativeTimes();
    
    // Also call it after a short delay to make sure it works
    setTimeout(function() {
        // console.log('Calling updateRelativeTimes after delay...');
        updateRelativeTimes();
    }, 1000);
    
    // Update every minute
    setInterval(function() {
        // console.log('Interval triggered, updating relative times...');
        updateRelativeTimes();
    }, 60000);
}

// Utility functions
function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Export functions for use in templates
window.ParkPal = {
    refreshStatus,
    showAlert,
    formatDateTime,
    updateStatusDisplay,
    updateRelativeTimes,
    initializeRelativeTimes
};

// Test function to verify JavaScript is working
function testJavaScript() {
    // console.log('Test JavaScript function called!');
    alert('JavaScript is working! Current time: ' + new Date().toLocaleString());
    
    // Test relative time calculation
    const testTimestamp = '2025-08-09T00:45:58.426+0300';
    const testDate = new Date(testTimestamp);
    const now = new Date();
    const diffMs = now - testDate;
    const diffMins = Math.floor(diffMs / 60000);
    
    alert(`Test timestamp: ${testTimestamp}\nParsed date: ${testDate}\nCurrent time: ${now}\nDifference: ${diffMins} minutes`);
    
    // Test updateRelativeTimes
    updateRelativeTimes();
}

function setDogCountZero(radio) {
    dogCount = document.getElementById('dog_count');
    is_occupied = radio.value;

    console.log(is_occupied);

    if (is_occupied == 'true') {
        dogCount.disabled = false;
    } else {
        dogCount.value = 0;
        dogCount.disabled = true;
    }

}