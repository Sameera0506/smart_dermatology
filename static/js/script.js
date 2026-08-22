// Smart Dermatology - JavaScript Functions

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('Smart Dermatology - Skin Disease Detection System Loaded');
});

// Smooth scroll for navigation links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth'
            });
        }
    });
});

// Auto-hide flash messages after 5 seconds
setTimeout(() => {
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(message => {
        message.style.transition = 'opacity 0.5s ease';
        message.style.opacity = '0';
        setTimeout(() => {
            message.remove();
        }, 500);
    });
}, 5000);

// Form validation
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (form) {
        form.addEventListener('submit', function(e) {
            const inputs = form.querySelectorAll('input[required]');
            let isValid = true;
            
            inputs.forEach(input => {
                if (!input.value.trim()) {
                    isValid = false;
                    input.style.borderColor = '#C62828';
                } else {
                    input.style.borderColor = '#4CAF50';
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                alert('Please fill in all required fields');
            }
        });
    }
}

// File upload preview enhancement
function enhanceFileUpload() {
    const fileInput = document.getElementById('file-input');
    if (fileInput) {
        const uploadContainer = fileInput.closest('.upload-container');
        
        // Drag and drop support
        uploadContainer.addEventListener('dragover', function(e) {
            e.preventDefault();
            this.style.borderColor = '#2E7D32';
            this.style.backgroundColor = '#E8F5E9';
        });
        
        uploadContainer.addEventListener('dragleave', function(e) {
            e.preventDefault();
            this.style.borderColor = '';
            this.style.backgroundColor = '';
        });
        
        uploadContainer.addEventListener('drop', function(e) {
            e.preventDefault();
            this.style.borderColor = '';
            this.style.backgroundColor = '';
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                const event = new Event('change');
                fileInput.dispatchEvent(event);
            }
        });
    }
}

// Enhanced geolocation function with better error handling
function getUserLocation() {
    const statusDiv = document.getElementById('location-status');
    const statusText = statusDiv.querySelector('.status-text');
    const statusIcon = statusDiv.querySelector('.status-icon');
    
    if (!statusDiv) {
        console.error('Location status element not found');
        return;
    }
    
    statusDiv.style.display = 'block';
    statusText.textContent = 'Getting your location...';
    statusIcon.textContent = '⏳';
    
    if (!navigator.geolocation) {
        statusText.textContent = 'Geolocation is not supported by this browser.';
        statusIcon.textContent = '❌';
        hideStatusAfterDelay(statusDiv);
        return;
    }
    
    navigator.geolocation.getCurrentPosition(
        function(position) {
            const lat = position.coords.latitude;
            const lng = position.coords.longitude;
            
            statusText.textContent = 'Location detected! Redirecting to search...';
            statusIcon.textContent = '✅';
            
            // Create a hidden form and submit it via POST
            const form = document.createElement('form');
            form.method = 'POST';
            form.action = '/search_dermatologists';
            
            const locationInput = document.createElement('input');
            locationInput.type = 'hidden';
            locationInput.name = 'location';
            locationInput.value = lat.toFixed(4) + ',' + lng.toFixed(4);
            
            form.appendChild(locationInput);
            document.body.appendChild(form);
            form.submit();
        },
        function(error) {
            let errorMessage = 'Unable to get your location.';
            switch(error.code) {
                case error.PERMISSION_DENIED:
                    errorMessage = 'Location permission denied. Please enable location access.';
                    break;
                case error.POSITION_UNAVAILABLE:
                    errorMessage = 'Location information unavailable.';
                    break;
                case error.TIMEOUT:
                    errorMessage = 'Location request timed out.';
                    break;
            }
            statusText.textContent = errorMessage;
            statusIcon.textContent = '❌';
            hideStatusAfterDelay(statusDiv);
        },
        {
            enableHighAccuracy: true,
            timeout: 10000,
            maximumAge: 0
        }
    );
}

// Helper function to hide status after delay
function hideStatusAfterDelay(statusDiv) {
    setTimeout(() => {
        statusDiv.style.display = 'none';
    }, 5000);
}

// Initialize enhancements
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', enhanceFileUpload);
} else {
    enhanceFileUpload();
}
