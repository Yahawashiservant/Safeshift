/**
 * ScrollChain Command Center Main JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    console.log('ScrollChain Command Center Initialized');
    
    // Quantum time counter simulation
    startQuantumTimeCounter();
    
    // Add sync button functionality
    const syncButton = document.querySelector('.header-actions .btn-dark');
    if (syncButton) {
        syncButton.addEventListener('click', function() {
            this.querySelector('i').classList.add('fa-spin');
            setTimeout(() => {
                this.querySelector('i').classList.remove('fa-spin');
                showNotification('System synchronized successfully');
            }, 1500);
        });
    }
});

/**
 * Simulates a quantum time counter incrementing at intervals
 */
function startQuantumTimeCounter() {
    // Get quantum time element
    const quantumTimeElement = document.querySelector('.quantum-time');
    if (!quantumTimeElement) return;
    
    // Parse current quantum time
    let baseValue = parseFloat(quantumTimeElement.innerText);
    if (isNaN(baseValue)) baseValue = 73468.0;
    
    // Update at random intervals
    setInterval(() => {
        baseValue += Math.random() * 0.01;
        quantumTimeElement.innerText = baseValue.toFixed(4) + ' ';
        
        // Append the small QT text
        const smallElement = document.createElement('small');
        smallElement.textContent = 'QT';
        quantumTimeElement.appendChild(smallElement);
    }, 3000);
}

/**
 * Shows a notification toast
 * @param {string} message - The notification message
 * @param {string} type - Notification type (success, error, warning, info)
 */
function showNotification(message, type = 'success') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-icon">
            <i class="fas ${type === 'success' ? 'fa-check-circle' : 
                           type === 'error' ? 'fa-exclamation-circle' : 
                           type === 'warning' ? 'fa-exclamation-triangle' : 'fa-info-circle'}"></i>
        </div>
        <div class="notification-message">${message}</div>
    `;
    
    // Add to document
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);
    
    // Remove after delay
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            notification.remove();
        }, 300);
    }, 3000);
}

/**
 * Sends an API command to the backend
 * @param {string} action - The action to perform
 * @param {Object} data - Additional data to send
 * @returns {Promise} - Promise resolving to the API response
 */
function sendApiCommand(action, data = {}) {
    return fetch('/api/command', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            action: action,
            ...data
        })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        return response.json();
    });
}

/**
 * Formats a timestamp for display
 * @param {string} timestamp - ISO timestamp string
 * @returns {string} - Formatted timestamp
 */
function formatTimestamp(timestamp) {
    if (!timestamp) return 'Never';
    
    try {
        const date = new Date(timestamp);
        return date.toLocaleString();
    } catch (e) {
        return timestamp;
    }
}

/**
 * Animates a value counting up or down
 * @param {HTMLElement} element - The element to update
 * @param {number} start - Starting value
 * @param {number} end - Ending value
 * @param {number} duration - Animation duration in milliseconds
 * @param {string} prefix - Prefix to add before the number
 * @param {string} suffix - Suffix to add after the number
 */
function animateValue(element, start, end, duration = 1000, prefix = '', suffix = '') {
    if (!element) return;
    
    let startTime = null;
    
    function animate(timestamp) {
        if (!startTime) startTime = timestamp;
        const progress = Math.min((timestamp - startTime) / duration, 1);
        const value = Math.floor(progress * (end - start) + start);
        element.textContent = `${prefix}${value}${suffix}`;
        
        if (progress < 1) {
            window.requestAnimationFrame(animate);
        }
    }
    
    window.requestAnimationFrame(animate);
}
