/**
 * YourFit AI - Main JavaScript Application
 */

// Global variables
let currentUser = null;

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    checkAuthStatus();
});

// Initialize the application
function initializeApp() {
    console.log('YourFit AI initialized');
    
    // Set up tooltips if Bootstrap is available
    if (typeof bootstrap !== 'undefined') {
        var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
}

// Setup event listeners
function setupEventListeners() {
    // Home page recommendation form
    const recommendationForm = document.getElementById('recommendation-form');
    if (recommendationForm) {
        recommendationForm.addEventListener('submit', handleRecommendationSubmit);
    }
    
    // Login form
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
    
    // Register form
    const registerForm = document.getElementById('register-form');
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegister);
    }
}

// Check authentication status
async function checkAuthStatus() {
    try {
        const response = await fetch('/api/user');
        if (response.ok) {
            const userData = await response.json();
            currentUser = userData;
            updateAuthUI(true, userData);
        } else {
            updateAuthUI(false);
        }
    } catch (error) {
        console.log('Not authenticated');
        updateAuthUI(false);
    }
}

// Update authentication UI
function updateAuthUI(isAuthenticated, userData = null) {
    const authLinks = document.getElementById('auth-links');
    if (!authLinks) return;
    
    if (isAuthenticated && userData) {
        authLinks.innerHTML = `
            <div class="dropdown">
                <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
                    <i class="fas fa-user-circle me-1"></i>${userData.username}
                </a>
                <ul class="dropdown-menu">
                    <li><a class="dropdown-item" href="/dashboard"><i class="fas fa-tachometer-alt me-2"></i>Dashboard</a></li>
                    <li><hr class="dropdown-divider"></li>
                    <li><a class="dropdown-item" href="#" onclick="logout()"><i class="fas fa-sign-out-alt me-2"></i>Logout</a></li>
                </ul>
            </div>
        `;
    } else {
        authLinks.innerHTML = `
            <a class="nav-link" href="#" onclick="showLogin()">
                <i class="fas fa-sign-in-alt me-1"></i>Login
            </a>
        `;
    }
}

// Handle recommendation form submission
async function handleRecommendationSubmit(e) {
    e.preventDefault();
    
    const submitBtn = e.target.querySelector('button[type="submit"]');
    const originalText = submitBtn.innerHTML;
    
    // Show loading state
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Getting Recommendation...';
    submitBtn.disabled = true;
    
    try {
        const formData = new FormData(e.target);
        const data = {
            height: formData.get('height'),
            body_shape: formData.get('body_shape'),
            leg_ratio: formData.get('leg_ratio'),
            shoulder: formData.get('shoulder'),
            torso: formData.get('torso'),
            gender: formData.get('gender'),
            occasion: formData.get('occasion')
        };
        
        // Validate required fields
        for (const [key, value] of Object.entries(data)) {
            if (!value) {
                showAlert(`Please select ${key.replace('_', ' ')}`, 'warning');
                return;
            }
        }
        
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            // Show recommendation result
            showRecommendationResult(result.recommendations, result.confidences, result.avg_confidence);
        } else {
            showAlert(result.error || 'Error getting recommendation', 'danger');
        }
    } catch (error) {
        console.error('Error:', error);
        showAlert('Network error. Please try again.', 'danger');
    } finally {
        // Restore button
        submitBtn.innerHTML = originalText;
        submitBtn.disabled = false;
    }
}

// Show recommendation result
function showRecommendationResult(recommendations, confidences, avgConfidence) {
    const resultDiv = document.getElementById('recommendation-result');
    
    if (resultDiv) {
        // Update each recommendation
        for (let i = 1; i <= 3; i++) {
            const recEl = document.getElementById(`recommendation-${i}`);
            const confEl = document.getElementById(`confidence-${i}`);
            
            if (recEl && confEl) {
                recEl.textContent = recommendations[i-1];
                confEl.textContent = confidences[i-1];
            }
        }
        
        // Update average confidence
        const avgConfEl = document.getElementById('avg-confidence-level');
        if (avgConfEl) {
            avgConfEl.textContent = avgConfidence;
        }
        
        resultDiv.style.display = 'block';
        resultDiv.classList.add('fade-in');
        
        // Scroll to result
        resultDiv.scrollIntoView({ behavior: 'smooth' });
    }
    
    showAlert('Recommendations generated successfully!', 'success');
}

// Handle login
async function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('login-username').value;
    const password = document.getElementById('login-password').value;
    
    if (!username || !password) {
        showAlert('Please enter both username and password', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, password })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showAlert('Login successful!', 'success');
            currentUser = result.user;
            updateAuthUI(true, result.user);
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('loginModal'));
            if (modal) modal.hide();
            
            // Reset form
            e.target.reset();
            
            // Redirect to dashboard if on home page
            if (window.location.pathname === '/') {
                setTimeout(() => {
                    window.location.href = '/dashboard';
                }, 1500);
            }
        } else {
            showAlert(result.error || 'Login failed', 'danger');
        }
    } catch (error) {
        console.error('Error:', error);
        showAlert('Network error. Please try again.', 'danger');
    }
}

// Handle registration
async function handleRegister(e) {
    e.preventDefault();
    
    const username = document.getElementById('register-username').value;
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;
    const gender = document.getElementById('register-gender').value;
    
    // Basic validation
    if (!username || !email || !password || !gender) {
        showAlert('Please fill all fields', 'warning');
        return;
    }
    
    if (password.length < 6) {
        showAlert('Password must be at least 6 characters long', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, email, password, gender })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showAlert('Registration successful! Please login.', 'success');
            
            // Close modal and show login
            const modal = bootstrap.Modal.getInstance(document.getElementById('registerModal'));
            if (modal) modal.hide();
            
            // Reset form
            e.target.reset();
            
            // Show login modal after a delay
            setTimeout(() => {
                showLogin();
            }, 1000);
        } else {
            showAlert(result.error || 'Registration failed', 'danger');
        }
    } catch (error) {
        console.error('Error:', error);
        showAlert('Network error. Please try again.', 'danger');
    }
}

// Show login modal
function showLogin() {
    const modal = new bootstrap.Modal(document.getElementById('loginModal'));
    
    // Hide register modal if open
    const registerModal = bootstrap.Modal.getInstance(document.getElementById('registerModal'));
    if (registerModal) registerModal.hide();
    
    modal.show();
}

// Show register modal
function showRegister() {
    const modal = new bootstrap.Modal(document.getElementById('registerModal'));
    
    // Hide login modal if open
    const loginModal = bootstrap.Modal.getInstance(document.getElementById('loginModal'));
    if (loginModal) loginModal.hide();
    
    modal.show();
}

// Logout function
async function logout() {
    try {
        const response = await fetch('/api/logout', { method: 'POST' });
        if (response.ok) {
            showAlert('Logged out successfully!', 'success');
            currentUser = null;
            updateAuthUI(false);
            
            // Redirect to home if on protected page
            if (window.location.pathname === '/dashboard') {
                setTimeout(() => {
                    window.location.href = '/';
                }, 1500);
            }
        }
    } catch (error) {
        console.error('Error logging out:', error);
        showAlert('Error logging out', 'danger');
    }
}

// Show alert/notification
function showAlert(message, type = 'info') {
    // Create alert element
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = `
        top: 20px;
        right: 20px;
        z-index: 9999;
        min-width: 300px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    `;
    
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Add to body
    document.body.appendChild(alertDiv);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
    
    // Add dismiss functionality if Bootstrap is not available
    const closeBtn = alertDiv.querySelector('.btn-close');
    if (closeBtn) {
        closeBtn.addEventListener('click', () => {
            alertDiv.remove();
        });
    }
}

// Utility function to format date
function formatDate(dateString) {
    const options = { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

// Utility function to capitalize first letter
function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

// API helper function
async function apiCall(endpoint, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        },
    };
    
    const config = { ...defaultOptions, ...options };
    
    try {
        const response = await fetch(endpoint, config);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || `HTTP error! status: ${response.status}`);
        }
        
        return data;
    } catch (error) {
        console.error('API call failed:', error);
        throw error;
    }
}

// Smooth scroll utility
function smoothScrollTo(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }
}

// Loading state utility
function setLoadingState(element, loading = true, originalText = '') {
    if (loading) {
        element.dataset.originalText = element.innerHTML;
        element.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Loading...';
        element.disabled = true;
    } else {
        element.innerHTML = originalText || element.dataset.originalText || element.innerHTML;
        element.disabled = false;
    }
}

// Form validation utility
function validateForm(form) {
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
        }
    });
    
    return isValid;
}

// Export functions for global access
window.YourFitAI = {
    showLogin,
    showRegister,
    logout,
    showAlert,
    apiCall,
    smoothScrollTo,
    setLoadingState,
    validateForm
};