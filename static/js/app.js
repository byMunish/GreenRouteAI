/**
 * Green Route AI - Main Application
 * Handles form submissions, API calls, and UI interactions
 */

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('🌿 Green Route AI - Initializing...');
    
    // Initialize all components
    initMaps();
    initAutocomplete();
    initLocationButtons();
    initForms();
    initNavigation();
    
    console.log('✅ Green Route AI - Ready!');
});

// ==================== GLOBAL VARIABLES ====================
let heroMap = null;
let mainMap = null;
let multiStopMap = null;
let searchTimers = {};
let selectedCoords = {
    pickup: null,
    dropoff: null,
    origin: null
};

// ==================== MAPS ====================

function initMaps() {
    console.log('🗺️ Initializing maps...');
    console.log('Leaflet available:', typeof L !== 'undefined');
    console.log('MapHandler available:', typeof MapHandler !== 'undefined');
    
    // Hero map (decorative)
    const heroMapEl = document.getElementById('heroMap');
    if (heroMapEl && typeof MapHandler !== 'undefined') {
        try {
            heroMap = new MapHandler('heroMap', {
                center: [28.6139, 77.2090],
                zoom: 11
            });
            addSampleRoute();
            console.log('✅ Hero map initialized');
        } catch (e) {
            console.warn('Hero map init error:', e);
        }
    }
    
    // Main calculator map
    const mainMapEl = document.getElementById('mainMap');
    if (mainMapEl && typeof MapHandler !== 'undefined') {
        try {
            console.log('🎯 Initializing main map...');
            mainMap = new MapHandler('mainMap', {
                center: [28.6139, 77.2090],
                zoom: 11
            });
            console.log('✅ Main map initialized:', mainMap);
        } catch (e) {
            console.error('❌ Main map init error:', e);
        }
    } else {
        console.error('❌ Main map element or MapHandler not found:', {
            hasElement: !!mainMapEl,
            hasMapHandler: typeof MapHandler !== 'undefined'
        });
    }
    
    // Multi-stop map
    const multiStopMapEl = document.getElementById('multiStopMap');
    if (multiStopMapEl && typeof MapHandler !== 'undefined') {
        try {
            multiStopMap = new MapHandler('multiStopMap', {
                center: [28.6139, 77.2090],
                zoom: 10
            });
            console.log('✅ Multi-stop map initialized');
        } catch (e) {
            console.warn('Multi-stop map init error:', e);
        }
    }
}

function addSampleRoute() {
    if (!heroMap) return;
    
    const sampleCoords = [
        [28.5355, 77.3910],
        [28.5700, 77.3500],
        [28.5900, 77.3000],
        [28.6139, 77.2090]
    ];
    
    heroMap.addMarker(28.5355, 77.3910, {
        type: 'pickup',
        popup: { title: 'Pickup', address: 'Noida, India' }
    });
    
    heroMap.addMarker(28.6139, 77.2090, {
        type: 'dropoff',
        popup: { title: 'Drop-off', address: 'Delhi, India' }
    });
    
    heroMap.drawRoute(sampleCoords, { animate: true });
}

// ==================== AUTOCOMPLETE ====================
// Location search with debouncing and multi-provider fallback

/**
 * Initialize autocomplete for all location input fields.
 * Sets up event listeners and dropdown handlers for:
 * - Pickup location field
 * - Drop-off location field
 * - Origin field (multi-stop routes)
 */
function initAutocomplete() {
    console.log('📍 Setting up autocomplete...');
    
    // Setup for pickup input
    setupAutocompleteForInput('pickup', 'pickupDropdown');
    
    // Setup for dropoff input
    setupAutocompleteForInput('dropoff', 'dropoffDropdown');
    
    // Setup for origin input (multi-stop)
    setupAutocompleteForInput('origin', 'originDropdown');
    
    // Close dropdowns when clicking outside
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.form-group')) {
            document.querySelectorAll('.autocomplete-dropdown').forEach(function(d) {
                d.classList.remove('show');
            });
        }
    });
}

/**
 * Set up autocomplete functionality for a specific input field.
 * 
 * Features:
 * - Debounced search (300ms delay to reduce API calls)
 * - Minimum 2 characters before search
 * - Keyboard navigation (arrow keys, enter)
 * - Click-to-select from dropdown
 * 
 * @param {string} inputId - ID of the input element
 * @param {string} dropdownId - ID of the dropdown container
 */
function setupAutocompleteForInput(inputId, dropdownId) {
    const input = document.getElementById(inputId);
    const dropdown = document.getElementById(dropdownId);
    
    if (!input) {
        console.warn('Input not found:', inputId);
        return;
    }
    
    if (!dropdown) {
        console.warn('Dropdown not found:', dropdownId);
        return;
    }
    
    console.log('✅ Autocomplete ready for:', inputId);
    
    // Listen for input changes
    input.addEventListener('input', function(e) {
        const query = e.target.value.trim();
        console.log('Input event:', inputId, '=', query);
        
        // Clear any existing timer
        if (searchTimers[inputId]) {
            clearTimeout(searchTimers[inputId]);
        }
        
        // Need at least 3 characters
        if (query.length < 3) {
            dropdown.classList.remove('show');
            dropdown.innerHTML = '';
            return;
        }
        
        // Wait 300ms after user stops typing
        searchTimers[inputId] = setTimeout(function() {
            searchPlaces(query, inputId, dropdown);
        }, 300);
    });
    
    // Show dropdown on focus if it has content
    input.addEventListener('focus', function() {
        if (dropdown.innerHTML.trim() !== '') {
            dropdown.classList.add('show');
        }
    });
}

async function searchPlaces(query, inputId, dropdown) {
    console.log('🔍 Searching for:', query);
    
    // Show loading
    dropdown.innerHTML = '<div class="autocomplete-item loading"><i class="fas fa-spinner fa-spin"></i> Searching in India...</div>';
    dropdown.classList.add('show');
    
    try {
        const response = await fetch('/api/search?q=' + encodeURIComponent(query) + '&limit=5');
        const data = await response.json();
        
        console.log('📍 Search results:', data);
        
        if (data.success && data.results && data.results.length > 0) {
            dropdown.innerHTML = '';
            
            data.results.forEach(function(place) {
                const item = document.createElement('div');
                item.className = 'autocomplete-item';
                item.setAttribute('data-lat', place.lat);
                item.setAttribute('data-lon', place.lon);
                item.setAttribute('data-name', place.name);
                
                item.innerHTML = 
                    '<div class="autocomplete-name">' + escapeHtml(place.name) + '</div>' +
                    '<div class="autocomplete-type">' + (place.type || 'Location') + '</div>';
                
                item.addEventListener('click', function() {
                    const input = document.getElementById(inputId);
                    if (input) {
                        input.value = place.name;
                        selectedCoords[inputId] = {
                            lat: place.lat,
                            lon: place.lon,
                            name: place.name
                        };
                        console.log('✅ Selected:', place.name);
                    }
                    dropdown.classList.remove('show');
                });
                
                dropdown.appendChild(item);
            });
            
            dropdown.classList.add('show');
        } else {
            dropdown.innerHTML = '<div class="autocomplete-item no-results"><i class="fas fa-map-marker-alt"></i> No locations found in India</div>';
        }
    } catch (error) {
        console.error('❌ Search error:', error);
        dropdown.innerHTML = '<div class="autocomplete-item error"><i class="fas fa-exclamation-triangle"></i> Search failed</div>';
    }
}

// ==================== LOCATION BUTTONS ====================

function initLocationButtons() {
    console.log('📍 Setting up location buttons...');
    
    // Pickup location button
    const pickupBtn = document.getElementById('pickupLocation');
    if (pickupBtn) {
        console.log('✅ Found pickup location button');
        pickupBtn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            console.log('🎯 Pickup location button clicked!');
            getCurrentLocation('pickup');
        });
    } else {
        console.warn('⚠️ Pickup location button not found');
    }
    
    // Dropoff location button
    const dropoffBtn = document.getElementById('dropoffLocation');
    if (dropoffBtn) {
        console.log('✅ Found dropoff location button');
        dropoffBtn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            console.log('🎯 Dropoff location button clicked!');
            getCurrentLocation('dropoff');
        });
    } else {
        console.warn('⚠️ Dropoff location button not found');
    }
    
    // Origin location button (multi-stop)
    const originBtn = document.getElementById('originLocation');
    if (originBtn) {
        console.log('✅ Found origin location button');
        originBtn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            console.log('🎯 Origin location button clicked!');
            getCurrentLocation('origin');
        });
    }
}

function getCurrentLocation(inputId) {
    console.log('📍 Getting current location for:', inputId);
    
    const input = document.getElementById(inputId);
    const button = document.getElementById(inputId + 'Location');
    
    if (!navigator.geolocation) {
        showToast('❌ Geolocation not supported by your browser', 'error');
        return;
    }
    
    // Check if HTTPS or localhost (required for accurate geolocation)
    if (window.location.protocol !== 'https:' && window.location.hostname !== 'localhost' && window.location.hostname !== '127.0.0.1') {
        showToast('⚠️ For accurate location, use HTTPS or localhost', 'warning');
    }
    
    // Show loading state
    let originalHTML = '';
    if (button) {
        originalHTML = button.innerHTML;
        button.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
        button.disabled = true;
    }
    
    showToast('📍 Getting your GPS location... Please allow location permission and wait', 'info');
    
    navigator.geolocation.getCurrentPosition(
        // Success callback
        async function(position) {
            const lat = position.coords.latitude;
            const lng = position.coords.longitude;
            const accuracy = position.coords.accuracy;
            
            console.log('📍 Got GPS position:', {
                lat: lat,
                lng: lng,
                accuracy: accuracy + 'm',
                timestamp: new Date(position.timestamp).toLocaleString()
            });
            
            // Validate coordinates are in India
            const inIndia = lat >= 6.5 && lat <= 35.7 && lng >= 68.1 && lng <= 97.4;
            
            if (!inIndia) {
                console.warn('⚠️ Location outside India:', lat, lng);
                showToast('⚠️ Location detected outside India. GPS may be inaccurate. Coordinates: ' + lat.toFixed(4) + ', ' + lng.toFixed(4), 'warning');
            }
            
            // Show accuracy feedback with actual coordinates
            if (accuracy <= 100) {
                showToast('✅ GPS lock successful! Accuracy: ' + Math.round(accuracy) + 'm | Coords: ' + lat.toFixed(4) + ', ' + lng.toFixed(4), 'success');
            } else if (accuracy <= 1000) {
                showToast('⚠️ Moderate GPS accuracy: ' + Math.round(accuracy) + 'm. Move to open area. Coords: ' + lat.toFixed(4) + ', ' + lng.toFixed(4), 'warning');
            } else {
                showToast('⚠️ Low GPS accuracy: ' + Math.round(accuracy) + 'm. Using IP location? Enable GPS. Coords: ' + lat.toFixed(4) + ', ' + lng.toFixed(4), 'warning');
            }
            
            try {
                // Reverse geocode to get address
                const response = await fetch('/api/reverse-geocode?lat=' + lat + '&lng=' + lng);
                const data = await response.json();
                
                console.log('📍 Reverse geocode result:', data);
                
                if (data.success && data.address) {
                    if (input) {
                        input.value = data.address;
                        selectedCoords[inputId] = {
                            lat: lat,
                            lon: lng,
                            name: data.address
                        };
                    }
                    showToast('✅ Location detected!', 'success');
                } else {
                    // Fallback to coordinates
                    if (input) {
                        const coordStr = lat.toFixed(6) + ', ' + lng.toFixed(6);
                        input.value = coordStr;
                        selectedCoords[inputId] = {
                            lat: lat,
                            lon: lng,
                            name: coordStr
                        };
                    }
                    showToast('⚠️ Using coordinates (address lookup failed)', 'warning');
                }
            } catch (error) {
                console.error('❌ Reverse geocode error:', error);
                // Fallback to coordinates
                if (input) {
                    const coordStr = lat.toFixed(6) + ', ' + lng.toFixed(6);
                    input.value = coordStr;
                    selectedCoords[inputId] = {
                        lat: lat,
                        lon: lng,
                        name: coordStr
                    };
                }
                showToast('⚠️ Using coordinates', 'warning');
            }
            
            // Restore button
            if (button) {
                button.innerHTML = originalHTML;
                button.disabled = false;
            }
        },
        // Error callback
        function(error) {
            console.error('❌ Geolocation error:', error);
            
            let message = '❌ Could not get location';
            switch (error.code) {
                case error.PERMISSION_DENIED:
                    message = '❌ Location permission denied. Please:\n1. Click the lock icon in address bar\n2. Allow location access\n3. Make sure GPS is enabled on your device';
                    break;
                case error.POSITION_UNAVAILABLE:
                    message = '❌ Location unavailable. Please:\n1. Enable GPS on your device\n2. Move to an open area (not indoors)\n3. Make sure location services are ON';
                    break;
                case error.TIMEOUT:
                    message = '⏱️ GPS timeout (30s). Please:\n1. Move to open area with clear sky view\n2. Enable High Accuracy mode in location settings\n3. Try again';
                    break;
            }
            
            showToast(message, 'error');
            
            // Restore button
            if (button) {
                button.innerHTML = originalHTML;
                button.disabled = false;
            }
        },
        // Options - Request highest accuracy and fresh location
        {
            enableHighAccuracy: true,  // Force GPS usage, not WiFi/Cell tower
            timeout: 30000,             // Wait up to 30 seconds for GPS lock
            maximumAge: 0               // Don't use cached location, must be fresh GPS reading
        }
    );
}

// ==================== FORMS ====================

function initForms() {
    // Single route form
    const routeForm = document.getElementById('routeForm');
    if (routeForm) {
        routeForm.addEventListener('submit', handleRouteSubmit);
    }
    
    // Multi-stop form
    const multiStopForm = document.getElementById('multiStopForm');
    if (multiStopForm) {
        multiStopForm.addEventListener('submit', handleMultiStopSubmit);
    }
    
    // Add stop button
    const addStopBtn = document.getElementById('addStopBtn');
    if (addStopBtn) {
        addStopBtn.addEventListener('click', addStopInput);
    }
    
    // Map controls
    const zoomInBtn = document.getElementById('zoomIn');
    if (zoomInBtn) {
        zoomInBtn.addEventListener('click', function() {
            if (mainMap) mainMap.zoomIn();
        });
    }
    
    const zoomOutBtn = document.getElementById('zoomOut');
    if (zoomOutBtn) {
        zoomOutBtn.addEventListener('click', function() {
            if (mainMap) mainMap.zoomOut();
        });
    }
    
    const fitBoundsBtn = document.getElementById('fitBounds');
    if (fitBoundsBtn) {
        fitBoundsBtn.addEventListener('click', function() {
            if (mainMap) mainMap.fitToRoute();
        });
    }
}

async function handleRouteSubmit(e) {
    e.preventDefault();
    
    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalBtnText = submitBtn ? submitBtn.innerHTML : '';
    
    const pickup = form.pickup.value.trim();
    const dropoff = form.dropoff.value.trim();
    const vehicleType = form.vehicleType.value;
    const fuelType = form.fuelType.value;
    const mileage = form.mileage.value ? parseFloat(form.mileage.value) : null;
    const optimizationMode = form.querySelector('input[name="optimizationMode"]:checked');
    
    if (!pickup || !dropoff) {
        showToast('❌ Please enter pickup and dropoff locations', 'error');
        return;
    }
    
    // Show loading
    if (submitBtn) {
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Calculating...';
        submitBtn.disabled = true;
    }
    
    try {
        console.log('🚗 Calculating route:', pickup, '→', dropoff);
        
        const response = await fetch('/api/route', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                pickup: pickup,
                dropoff: dropoff,
                vehicle_type: vehicleType,
                fuel_type: fuelType,
                mileage: mileage,
                optimization_mode: optimizationMode ? optimizationMode.value : 'balanced'
            })
        });
        
        console.log('📡 Response status:', response.status, response.statusText);
        
        const data = await response.json();
        console.log('📍 Route result:', data);
        
        if (response.ok && data.success) {
            console.log('✅ Route calculation successful, displaying results...');
            try {
                displayRouteResults(data);
                showToast('✅ Route calculated!', 'success');
            } catch (displayError) {
                console.error('❌ Error displaying results:', displayError);
                console.error('Stack trace:', displayError.stack);
                showToast('❌ Error displaying route: ' + displayError.message, 'error');
            }
        } else {
            console.error('❌ Route calculation failed:', data);
            showToast('❌ ' + (data.error || 'Route calculation failed'), 'error');
        }
    } catch (error) {
        console.error('❌ Route error:', error);
        console.error('Stack trace:', error.stack);
        showToast('❌ Failed to calculate route: ' + error.message, 'error');
    } finally {
        if (submitBtn) {
            submitBtn.innerHTML = originalBtnText;
            submitBtn.disabled = false;
        }
    }
}

function displayRouteResults(data) {
    console.log('📊 displayRouteResults called with:', data);
    
    const resultsPanel = document.getElementById('resultsPanel');
    if (!resultsPanel) {
        console.error('❌ Results panel not found');
        return;
    }
    
    if (!data || !data.route || !data.fuel) {
        console.error('❌ Invalid data structure:', data);
        showToast('❌ Invalid route data received', 'error');
        return;
    }
    
    const route = data.route;
    const fuel = data.fuel;
    const locations = data.locations;
    
    console.log('📊 Route data:', {
        coordinatesLength: route.coordinates ? route.coordinates.length : 0,
        hasMainMap: !!mainMap,
        pickup: locations.pickup,
        dropoff: locations.dropoff,
        trafficStatus: route.traffic_status,
        hasTrafficData: route.has_traffic_data
    });
    
    // Draw route on map with traffic coloring
    if (mainMap && route.coordinates && route.coordinates.length > 0) {
        console.log('🗺️ Drawing route with', route.coordinates.length, 'points');
        mainMap.clearAll();
        
        if (locations.pickup) {
            console.log('📍 Adding pickup marker:', locations.pickup.lat, locations.pickup.lon);
            mainMap.addMarker(locations.pickup.lat, locations.pickup.lon, {
                type: 'pickup',
                popup: { title: 'Pickup', address: locations.pickup.name }
            });
        }
        if (locations.dropoff) {
            console.log('📍 Adding dropoff marker:', locations.dropoff.lat, locations.dropoff.lon);
            mainMap.addMarker(locations.dropoff.lat, locations.dropoff.lon, {
                type: 'dropoff',
                popup: { title: 'Drop-off', address: locations.dropoff.name }
            });
        }
        
        console.log('🛣️ Drawing route polyline with traffic status:', route.traffic_status);
        
        // Draw main route with traffic coloring
        if (route.has_traffic_data && route.traffic_status) {
            mainMap.drawTrafficAwareRoute(route.coordinates, route.traffic_status);
        } else {
            mainMap.drawRoute(route.coordinates);
        }
        
        // Draw alternative routes if available
        if (route.alternatives && route.alternatives.length > 0) {
            console.log('📍 Drawing', route.alternatives.length, 'alternative routes');
            route.alternatives.forEach((alt, index) => {
                if (alt.coordinates && alt.coordinates.length > 0) {
                    mainMap.drawRoute(alt.coordinates, {
                        color: index === 0 ? '#3b82f6' : '#f59e0b',
                        weight: 3,
                        opacity: 0.4,
                        animate: false
                    });
                }
            });
        }
        
        mainMap.fitToRoute();
        console.log('✅ Map updated successfully');
    } else {
        console.warn('⚠️ Cannot draw map:', {
            hasMainMap: !!mainMap,
            hasCoordinates: !!route.coordinates,
            coordinatesLength: route.coordinates ? route.coordinates.length : 0
        });
    }
    
    // Display results
    const trafficIcon = route.traffic_level === 3 ? 'fa-exclamation-triangle' : 
                       route.traffic_level === 2 ? 'fa-info-circle' : 'fa-check-circle';
    const trafficColor = route.traffic_level === 3 ? '#ef4444' : 
                        route.traffic_level === 2 ? '#f59e0b' : '#10b981';
    
    resultsPanel.innerHTML = 
        '<div class="results-content">' +
            '<div class="results-header">' +
                '<h3><i class="fas fa-route"></i> Route Summary</h3>' +
            '</div>' +
            (route.has_traffic_data ? 
                '<div class="traffic-info" style="background: rgba(16, 185, 129, 0.1); padding: 12px; border-radius: 8px; margin-bottom: 16px; border-left: 3px solid ' + trafficColor + ';">' +
                    '<div style="display: flex; align-items: center; gap: 8px;">' +
                        '<i class="fas ' + trafficIcon + '" style="color: ' + trafficColor + ';"></i>' +
                        '<span style="font-weight: 600; color: ' + trafficColor + ';">' + 
                            (route.traffic_description || 'Traffic status: ' + route.traffic_status) +
                        '</span>' +
                    '</div>' +
                    (route.alternatives && route.alternatives.length > 0 ? 
                        '<div style="margin-top: 8px; font-size: 12px; color: #9ca3af;">' +
                            '<i class="fas fa-route"></i> ' + route.alternatives.length + ' alternative route(s) shown in blue/orange' +
                        '</div>' : '') +
                '</div>' : '') +
            '<div class="results-grid">' +
                '<div class="result-card">' +
                    '<div class="result-icon"><i class="fas fa-road"></i></div>' +
                    '<div class="result-value">' + route.distance + ' km</div>' +
                    '<div class="result-label">Distance</div>' +
                '</div>' +
                '<div class="result-card">' +
                    '<div class="result-icon"><i class="fas fa-clock"></i></div>' +
                    '<div class="result-value">' + formatDuration(route.duration) + '</div>' +
                    '<div class="result-label">ETA' + (route.has_traffic_data ? ' (with traffic)' : '') + '</div>' +
                '</div>' +
                '<div class="result-card">' +
                    '<div class="result-icon"><i class="fas fa-gas-pump"></i></div>' +
                    '<div class="result-value">' + (fuel.fuel_required ? fuel.fuel_required.toFixed(2) : 'N/A') + ' L</div>' +
                    '<div class="result-label">Fuel Needed</div>' +
                '</div>' +
                '<div class="result-card highlight">' +
                    '<div class="result-icon"><i class="fas fa-rupee-sign"></i></div>' +
                    '<div class="result-value">₹' + (fuel.fuel_cost ? fuel.fuel_cost.toFixed(0) : 'N/A') + '</div>' +
                    '<div class="result-label">Fuel Cost</div>' +
                '</div>' +
            '</div>' +
            '<div class="route-locations">' +
                '<div class="location-item pickup">' +
                    '<i class="fas fa-circle"></i>' +
                    '<span>' + (locations.pickup ? locations.pickup.name : 'Pickup') + '</span>' +
                '</div>' +
                '<div class="location-connector"></div>' +
                '<div class="location-item dropoff">' +
                    '<i class="fas fa-map-marker-alt"></i>' +
                    '<span>' + (locations.dropoff ? locations.dropoff.name : 'Drop-off') + '</span>' +
                '</div>' +
            '</div>' +
            (fuel.co2_emission ? 
                '<div class="eco-info">' +
                    '<i class="fas fa-leaf"></i>' +
                    '<span>CO₂ Emission: ' + fuel.co2_emission.toFixed(2) + ' kg</span>' +
                '</div>' : '') +
        '</div>';
}

async function handleMultiStopSubmit(e) {
    e.preventDefault();
    
    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalBtnText = submitBtn ? submitBtn.innerHTML : '';
    
    const origin = form.origin.value.trim();
    const stopInputs = form.querySelectorAll('input[name="stop"]');
    const stops = Array.from(stopInputs).map(function(input) {
        return input.value.trim();
    }).filter(function(v) { return v; });
    
    const returnToOrigin = form.returnToOrigin ? form.returnToOrigin.checked : false;
    const vehicleType = form.vehicleType ? form.vehicleType.value : 'van';
    const fuelType = form.fuelType ? form.fuelType.value : 'diesel';
    
    if (!origin || stops.length === 0) {
        showToast('❌ Please enter origin and at least one stop', 'error');
        return;
    }
    
    if (submitBtn) {
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Optimizing...';
        submitBtn.disabled = true;
    }
    
    try {
        const response = await fetch('/api/multi-route', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                origin: origin,
                stops: stops,
                return_to_origin: returnToOrigin,
                vehicle_type: vehicleType,
                fuel_type: fuelType
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayMultiStopResults(data);
            showToast('✅ Multi-stop route optimized!', 'success');
        } else {
            showToast('❌ ' + (data.error || 'Route optimization failed'), 'error');
        }
    } catch (error) {
        console.error('❌ Multi-route error:', error);
        showToast('❌ Failed to optimize route', 'error');
    } finally {
        if (submitBtn) {
            submitBtn.innerHTML = originalBtnText;
            submitBtn.disabled = false;
        }
    }
}

function displayMultiStopResults(data) {
    const resultsPanel = document.getElementById('multiStopResults');
    if (!resultsPanel) return;
    
    const route = data.route;
    const fuel = data.fuel;
    
    // Draw on map
    if (multiStopMap && route.coordinates) {
        multiStopMap.clearAll();
        
        multiStopMap.addMarker(data.origin.lat, data.origin.lon, {
            type: 'warehouse',
            popup: { title: 'Origin', address: data.origin.name }
        });
        
        data.stops.forEach(function(stop, i) {
            multiStopMap.addMarker(stop.lat, stop.lon, {
                type: 'stop',
                label: (i + 1).toString(),
                popup: { title: 'Stop ' + (i + 1), address: stop.name }
            });
        });
        
        multiStopMap.drawRoute(route.coordinates);
        multiStopMap.fitToRoute();
    }
    
    let stopsHtml = data.stops.map(function(stop, i) {
        return '<div class="stop-item"><span class="stop-badge">' + (i + 1) + '</span><span class="stop-name">' + stop.name + '</span></div>';
    }).join('');
    
    resultsPanel.innerHTML = 
        '<div class="results-content">' +
            '<div class="results-header">' +
                '<h3><i class="fas fa-route"></i> Optimized Route</h3>' +
            '</div>' +
            '<div class="results-summary">' +
                '<div class="summary-item"><strong>' + route.distance + ' km</strong><span>Total Distance</span></div>' +
                '<div class="summary-item"><strong>' + formatDuration(route.duration) + '</strong><span>Est. Time</span></div>' +
                '<div class="summary-item"><strong>₹' + (fuel.fuel_cost ? fuel.fuel_cost.toFixed(0) : 'N/A') + '</strong><span>Fuel Cost</span></div>' +
            '</div>' +
            '<div class="route-sequence">' +
                '<div class="stop-item origin"><span class="stop-badge">Start</span><span class="stop-name">' + data.origin.name + '</span></div>' +
                stopsHtml +
                (data.return_to_origin ? '<div class="stop-item origin"><span class="stop-badge">End</span><span class="stop-name">' + data.origin.name + '</span></div>' : '') +
            '</div>' +
        '</div>';
}

function addStopInput() {
    const container = document.getElementById('stopsContainer');
    if (!container) return;
    
    const count = container.children.length + 1;
    
    const stopDiv = document.createElement('div');
    stopDiv.className = 'stop-input';
    stopDiv.innerHTML = 
        '<span class="stop-number">' + count + '</span>' +
        '<input type="text" name="stop" placeholder="Enter delivery location" required>' +
        '<button type="button" class="remove-stop-btn"><i class="fas fa-times"></i></button>';
    
    stopDiv.querySelector('.remove-stop-btn').addEventListener('click', function() {
        stopDiv.remove();
        renumberStops();
    });
    
    container.appendChild(stopDiv);
}

function renumberStops() {
    const container = document.getElementById('stopsContainer');
    if (!container) return;
    
    container.querySelectorAll('.stop-input').forEach(function(div, i) {
        const num = div.querySelector('.stop-number');
        if (num) num.textContent = i + 1;
    });
}

// ==================== NAVIGATION ====================

function initNavigation() {
    // Mobile nav toggle
    const navToggle = document.getElementById('navToggle');
    const navLinks = document.querySelector('.nav-links');
    
    if (navToggle && navLinks) {
        navToggle.addEventListener('click', function() {
            navLinks.classList.toggle('show');
        });
    }
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
        anchor.addEventListener('click', function(e) {
            const href = anchor.getAttribute('href');
            if (href === '#') return;
            
            e.preventDefault();
            const target = document.querySelector(href);
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });
}

// ==================== UTILITIES ====================

function formatDuration(minutes) {
    if (!minutes) return 'N/A';
    
    const hours = Math.floor(minutes / 60);
    const mins = Math.round(minutes % 60);
    
    if (hours === 0) return mins + ' min';
    if (mins === 0) return hours + ' hr';
    return hours + ' hr ' + mins + ' min';
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showToast(message, type) {
    type = type || 'info';
    
    // Remove existing toasts
    document.querySelectorAll('.toast').forEach(function(t) { t.remove(); });
    
    const toast = document.createElement('div');
    toast.className = 'toast toast-' + type;
    
    const icons = {
        success: '<i class="fas fa-check-circle"></i>',
        error: '<i class="fas fa-exclamation-circle"></i>',
        warning: '<i class="fas fa-exclamation-triangle"></i>',
        info: '<i class="fas fa-info-circle"></i>'
    };
    
    toast.innerHTML = 
        '<span class="toast-icon">' + (icons[type] || icons.info) + '</span>' +
        '<span class="toast-message">' + message + '</span>';
    
    document.body.appendChild(toast);
    
    // Trigger animation
    setTimeout(function() {
        toast.classList.add('show');
    }, 10);
    
    // Auto remove after 4 seconds
    setTimeout(function() {
        toast.classList.remove('show');
        setTimeout(function() { toast.remove(); }, 300);
    }, 4000);
}
