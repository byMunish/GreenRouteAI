/**
 * Green Route AI - Google Maps Handler
 * Handles all map-related functionality using Google Maps JavaScript API
 */

class MapHandler {
    constructor(containerId, options = {}) {
        this.containerId = containerId;
        this.map = null;
        this.markers = [];
        this.directionsService = null;
        this.directionsRenderer = null;
        this.bounds = null;
        this.geocoder = null;
        
        // Default options
        this.options = {
            center: { lat: 28.6139, lng: 77.2090 }, // Delhi, India
            zoom: 12,
            minZoom: 4,
            maxZoom: 18,
            mapTypeId: 'roadmap',
            ...options
        };
        
        this.init();
    }
    
    init() {
        // Initialize Google Maps
        this.map = new google.maps.Map(document.getElementById(this.containerId), {
            center: this.options.center,
            zoom: this.options.zoom,
            minZoom: this.options.minZoom,
            maxZoom: this.options.maxZoom,
            mapTypeId: google.maps.MapTypeId.ROADMAP,
            mapTypeControl: true,
            streetViewControl: true,
            fullscreenControl: true,
            zoomControl: true,
            zoomControlOptions: {
                position: google.maps.ControlPosition.RIGHT_BOTTOM
            }
        });
        
        // Initialize services
        this.directionsService = new google.maps.DirectionsService();
        this.directionsRenderer = new google.maps.DirectionsRenderer({
            suppressMarkers: false,
            polylineOptions: {
                strokeColor: '#4CAF50',
                strokeWeight: 5,
                strokeOpacity: 0.8
            }
        });
        this.directionsRenderer.setMap(this.map);
        this.geocoder = new google.maps.Geocoder();
        
        // Initialize bounds
        this.bounds = new google.maps.LatLngBounds();
    }
    
    /**
     * Add a marker to the map
     */
    addMarker(lat, lng, options = {}) {
        const position = { lat: parseFloat(lat), lng: parseFloat(lng) };
        
        const markerOptions = {
            position: position,
            map: this.map,
            title: options.title || '',
            icon: options.icon || null,
            ...options
        };
        
        const marker = new google.maps.Marker(markerOptions);
        
        // Add info window if content provided
        if (options.popup) {
            const infoWindow = new google.maps.InfoWindow({
                content: options.popup
            });
            
            marker.addListener('click', () => {
                infoWindow.open(this.map, marker);
            });
        }
        
        this.markers.push(marker);
        this.bounds.extend(position);
        
        return marker;
    }
    
    /**
     * Add pickup marker
     */
    addPickupMarker(lat, lng, address = '') {
        return this.addMarker(lat, lng, {
            title: 'Pickup Location',
            icon: {
                url: 'data:image/svg+xml;base64,' + btoa(`
                    <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24">
                        <circle cx="12" cy="12" r="10" fill="#4CAF50" stroke="white" stroke-width="2"/>
                        <text x="12" y="16" text-anchor="middle" fill="white" font-size="14" font-weight="bold">P</text>
                    </svg>
                `),
                scaledSize: new google.maps.Size(32, 32),
                anchor: new google.maps.Point(16, 16)
            },
            popup: `<div><strong>Pickup Location</strong><br>${address}</div>`
        });
    }
    
    /**
     * Add dropoff marker
     */
    addDropoffMarker(lat, lng, address = '') {
        return this.addMarker(lat, lng, {
            title: 'Dropoff Location',
            icon: {
                url: 'data:image/svg+xml;base64,' + btoa(`
                    <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24">
                        <circle cx="12" cy="12" r="10" fill="#f44336" stroke="white" stroke-width="2"/>
                        <text x="12" y="16" text-anchor="middle" fill="white" font-size="14" font-weight="bold">D</text>
                    </svg>
                `),
                scaledSize: new google.maps.Size(32, 32),
                anchor: new google.maps.Point(16, 16)
            },
            popup: `<div><strong>Dropoff Location</strong><br>${address}</div>`
        });
    }
    
    /**
     * Add waypoint marker
     */
    addWaypointMarker(lat, lng, index, address = '') {
        return this.addMarker(lat, lng, {
            title: `Stop ${index + 1}`,
            icon: {
                url: 'data:image/svg+xml;base64,' + btoa(`
                    <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24">
                        <circle cx="12" cy="12" r="10" fill="#FF9800" stroke="white" stroke-width="2"/>
                        <text x="12" y="16" text-anchor="middle" fill="white" font-size="12" font-weight="bold">${index + 1}</text>
                    </svg>
                `),
                scaledSize: new google.maps.Size(32, 32),
                anchor: new google.maps.Point(16, 16)
            },
            popup: `<div><strong>Stop ${index + 1}</strong><br>${address}</div>`
        });
    }
    
    /**
     * Clear all markers
     */
    clearMarkers() {
        this.markers.forEach(marker => {
            marker.setMap(null);
        });
        this.markers = [];
        this.bounds = new google.maps.LatLngBounds();
    }
    
    /**
     * Clear route
     */
    clearRoute() {
        this.directionsRenderer.setDirections({ routes: [] });
    }
    
    /**
     * Display route on map
     */
    displayRoute(routeData) {
        if (!routeData || !routeData.polyline) {
            console.error('Invalid route data');
            return;
        }
        
        try {
            // Decode polyline if it's a string
            let path;
            if (typeof routeData.polyline === 'string') {
                path = google.maps.geometry.encoding.decodePath(routeData.polyline);
            } else {
                path = routeData.polyline;
            }
            
            // Create polyline
            const polyline = new google.maps.Polyline({
                path: path,
                strokeColor: '#4CAF50',
                strokeWeight: 5,
                strokeOpacity: 0.8
            });
            
            polyline.setMap(this.map);
            
            // Fit map to route bounds
            const bounds = new google.maps.LatLngBounds();
            path.forEach(point => bounds.extend(point));
            this.map.fitBounds(bounds);
            
        } catch (error) {
            console.error('Error displaying route:', error);
        }
    }
    
    /**
     * Display directions result
     */
    displayDirections(origin, destination, waypoints = []) {
        const request = {
            origin: origin,
            destination: destination,
            waypoints: waypoints.map(wp => ({ location: wp, stopover: true })),
            optimizeWaypoints: true,
            travelMode: google.maps.TravelMode.DRIVING,
            unitSystem: google.maps.UnitSystem.METRIC,
            region: 'IN'
        };
        
        this.directionsService.route(request, (result, status) => {
            if (status === 'OK') {
                this.directionsRenderer.setDirections(result);
            } else {
                console.error('Directions request failed:', status);
            }
        });
    }
    
    /**
     * Fit map to show all markers
     */
    fitBounds() {
        if (this.markers.length > 0) {
            this.map.fitBounds(this.bounds);
            
            // Ensure minimum zoom level
            google.maps.event.addListenerOnce(this.map, 'bounds_changed', () => {
                if (this.map.getZoom() > 15) {
                    this.map.setZoom(15);
                }
            });
        }
    }
    
    /**
     * Set map center
     */
    setCenter(lat, lng, zoom = null) {
        const center = { lat: parseFloat(lat), lng: parseFloat(lng) };
        this.map.setCenter(center);
        
        if (zoom !== null) {
            this.map.setZoom(zoom);
        }
    }
    
    /**
     * Get current map center
     */
    getCenter() {
        const center = this.map.getCenter();
        return {
            lat: center.lat(),
            lng: center.lng()
        };
    }
    
    /**
     * Add click listener to map
     */
    onMapClick(callback) {
        this.map.addListener('click', (event) => {
            const lat = event.latLng.lat();
            const lng = event.latLng.lng();
            callback(lat, lng);
        });
    }
    
    /**
     * Geocode address to coordinates
     */
    geocodeAddress(address, callback) {
        this.geocoder.geocode({ address: address }, (results, status) => {
            if (status === 'OK' && results[0]) {
                const location = results[0].geometry.location;
                callback({
                    lat: location.lat(),
                    lng: location.lng(),
                    formatted_address: results[0].formatted_address
                });
            } else {
                callback(null);
            }
        });
    }
    
    /**
     * Reverse geocode coordinates to address
     */
    reverseGeocode(lat, lng, callback) {
        const latlng = { lat: parseFloat(lat), lng: parseFloat(lng) };
        
        this.geocoder.geocode({ location: latlng }, (results, status) => {
            if (status === 'OK' && results[0]) {
                callback(results[0].formatted_address);
            } else {
                callback(null);
            }
        });
    }
    
    /**
     * Enable/disable user interaction
     */
    setInteractive(interactive) {
        this.map.setOptions({
            gestureHandling: interactive ? 'cooperative' : 'none',
            disableDoubleClickZoom: !interactive,
            keyboardShortcuts: interactive
        });
    }
    
    /**
     * Resize map (call after container size changes)
     */
    resize() {
        google.maps.event.trigger(this.map, 'resize');
    }
    
    /**
     * Get map instance
     */
    getMap() {
        return this.map;
    }
}

// Export for use in other files
window.MapHandler = MapHandler;