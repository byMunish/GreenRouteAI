/**
 * Green Route AI - Map Handler
 * =================================
 * Handles all map-related functionality using Leaflet.js
 * 
 * Features:
 * - Interactive map rendering with OpenStreetMap tiles
 * - Custom marker creation (pickup, dropoff, waypoints)
 * - Route drawing with traffic-aware color coding
 * - Auto-zoom to fit all markers
 * - Popup information windows
 * 
 * Usage:
 *   const map = new MapHandler('mapContainer', { center: [28.6139, 77.2090], zoom: 12 });
 *   map.addMarker(28.6139, 77.2090, { type: 'pickup', popup: { title: 'Start' } });
 *   map.drawRoute(coordinates);
 * 
 * @class MapHandler
 * @author codewithmishu
 */

class MapHandler {
    /**
     * Initialize the map handler.
     * 
     * @param {string} containerId - ID of the HTML element to render map in
     * @param {Object} options - Configuration options
     * @param {Array} options.center - Initial center coordinates [lat, lon]
     * @param {number} options.zoom - Initial zoom level (4-18)
     * @param {number} options.minZoom - Minimum zoom level
     * @param {number} options.maxZoom - Maximum zoom level
     */
    constructor(containerId, options = {}) {
        this.containerId = containerId;
        this.map = null;
        this.markers = [];
        this.routeLayer = null;
        this.bounds = null;
        
        // Default options
        this.options = {
            center: [28.6139, 77.2090], // Delhi, India
            zoom: 12,
            minZoom: 4,
            maxZoom: 18,
            ...options
        };
        
        this.init();
    }
    
    init() {
        // Create map
        this.map = L.map(this.containerId, {
            center: this.options.center,
            zoom: this.options.zoom,
            minZoom: this.options.minZoom,
            maxZoom: this.options.maxZoom,
            zoomControl: false
        });
        
        // Add tile layer (OpenStreetMap - Light/Clear theme like Google Maps)
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
            maxZoom: 19
        }).addTo(this.map);
        
        // Add zoom control to bottom right
        L.control.zoom({
            position: 'bottomright'
        }).addTo(this.map);
    }
    
    /**
     * Add a marker to the map
     */
    addMarker(lat, lon, options = {}) {
        const defaultOptions = {
            type: 'default', // 'pickup', 'dropoff', 'waypoint'
            label: '',
            popup: null
        };
        
        const config = { ...defaultOptions, ...options };
        
        // Create custom icon based on type
        const icon = this.createIcon(config.type, config.label);
        
        const marker = L.marker([lat, lon], { icon }).addTo(this.map);
        
        if (config.popup) {
            marker.bindPopup(this.createPopupContent(config.popup));
        }
        
        this.markers.push(marker);
        return marker;
    }
    
    /**
     * Create custom marker icon
     */
    createIcon(type, label = '') {
        const colors = {
            pickup: '#10b981',    // Green
            dropoff: '#ef4444',   // Red
            waypoint: '#3b82f6',  // Blue
            default: '#8b5cf6'    // Purple
        };
        
        const color = colors[type] || colors.default;
        
        const html = `
            <div style="
                position: relative;
                width: 36px;
                height: 36px;
            ">
                <svg viewBox="0 0 36 48" width="36" height="48" style="position: absolute; top: -12px; left: 0;">
                    <path d="M18 0C8.06 0 0 8.06 0 18c0 13.5 18 30 18 30s18-16.5 18-30C36 8.06 27.94 0 18 0z" 
                          fill="${color}" stroke="white" stroke-width="2"/>
                    <circle cx="18" cy="18" r="8" fill="white"/>
                </svg>
                ${label ? `<span style="
                    position: absolute;
                    top: 4px;
                    left: 50%;
                    transform: translateX(-50%);
                    font-size: 12px;
                    font-weight: bold;
                    color: ${color};
                ">${label}</span>` : ''}
            </div>
        `;
        
        return L.divIcon({
            html: html,
            className: 'custom-marker-icon',
            iconSize: [36, 48],
            iconAnchor: [18, 48],
            popupAnchor: [0, -48]
        });
    }
    
    /**
     * Create popup content HTML
     */
    createPopupContent(data) {
        if (typeof data === 'string') {
            return data;
        }
        
        let html = '<div class="map-popup">';
        
        if (data.title) {
            html += `<h4 style="margin: 0 0 8px 0; color: #10b981; font-size: 14px;">${data.title}</h4>`;
        }
        
        if (data.address) {
            html += `<p style="margin: 0; font-size: 12px; color: #d1d5db; line-height: 1.4;">${data.address}</p>`;
        }
        
        if (data.details) {
            html += `<div style="margin-top: 8px; padding-top: 8px; border-top: 1px solid rgba(255,255,255,0.1);">`;
            for (const [key, value] of Object.entries(data.details)) {
                html += `<div style="display: flex; justify-content: space-between; font-size: 11px; color: #9ca3af; margin: 4px 0;">
                    <span>${key}:</span>
                    <span style="color: #fff;">${value}</span>
                </div>`;
            }
            html += '</div>';
        }
        
        html += '</div>';
        return html;
    }
    
    /**
     * Draw route on map with optional traffic coloring
     */
    drawRoute(coordinates, options = {}) {
        const defaultOptions = {
            color: '#10b981',
            weight: 5,
            opacity: 0.8,
            dashArray: null,
            animate: true,
            trafficLevel: null  // 1=light, 2=moderate, 3=heavy
        };
        
        const config = { ...defaultOptions, ...options };
        
        // Remove existing route
        this.clearRoute();
        
        // Determine color based on traffic level
        let routeColor = config.color;
        if (config.trafficLevel) {
            const trafficColors = {
                1: '#10b981',  // Green - light traffic
                2: '#f59e0b',  // Orange - moderate traffic
                3: '#ef4444'   // Red - heavy traffic
            };
            routeColor = trafficColors[config.trafficLevel] || config.color;
        }
        
        // Create polyline
        this.routeLayer = L.polyline(coordinates, {
            color: routeColor,
            weight: config.weight,
            opacity: config.opacity,
            dashArray: config.dashArray,
            lineCap: 'round',
            lineJoin: 'round'
        }).addTo(this.map);
        
        // Add animated dash effect if enabled
        if (config.animate) {
            this.animateRoute();
        }
        
        // Fit bounds to show entire route
        this.fitToRoute();
        
        return this.routeLayer;
    }
    
    /**
     * Draw route with traffic-aware coloring
     */
    drawTrafficAwareRoute(coordinates, trafficStatus, options = {}) {
        const trafficLevels = {
            'light': 1,
            'normal': 1,
            'moderate': 2,
            'heavy': 3
        };
        
        return this.drawRoute(coordinates, {
            ...options,
            trafficLevel: trafficLevels[trafficStatus] || 1
        });
    }
    
    /**
     * Draw multiple routes for comparison
     */
    drawMultipleRoutes(routes) {
        const colors = ['#10b981', '#3b82f6', '#f59e0b'];
        const layers = [];
        
        routes.forEach((route, index) => {
            const layer = L.polyline(route.geometry || route.coordinates, {
                color: colors[index % colors.length],
                weight: index === 0 ? 5 : 3,
                opacity: index === 0 ? 0.8 : 0.5,
                dashArray: index === 0 ? null : '10, 10'
            }).addTo(this.map);
            
            // Add tooltip with route info
            layer.bindTooltip(`
                <strong>${route.name}</strong><br>
                Distance: ${route.distance_formatted}<br>
                Time: ${route.duration_formatted}
            `, {
                sticky: true,
                direction: 'top'
            });
            
            layers.push(layer);
        });
        
        // Fit to first route
        if (routes.length > 0 && routes[0].geometry) {
            this.map.fitBounds(L.polyline(routes[0].geometry).getBounds(), {
                padding: [50, 50]
            });
        }
        
        return layers;
    }
    
    /**
     * Animate route line
     */
    animateRoute() {
        if (!this.routeLayer) return;
        
        let offset = 0;
        const animate = () => {
            offset = (offset + 1) % 20;
            this.routeLayer.setStyle({
                dashArray: `${20 - offset}, 20`
            });
            this.animationFrame = requestAnimationFrame(animate);
        };
        
        // Start animation briefly, then stop
        animate();
        setTimeout(() => {
            cancelAnimationFrame(this.animationFrame);
            this.routeLayer.setStyle({ dashArray: null });
        }, 2000);
    }
    
    /**
     * Fit map to show route
     */
    fitToRoute() {
        if (this.routeLayer) {
            this.map.fitBounds(this.routeLayer.getBounds(), {
                padding: [50, 50]
            });
        }
    }
    
    /**
     * Clear all markers
     */
    clearMarkers() {
        this.markers.forEach(marker => marker.remove());
        this.markers = [];
    }
    
    /**
     * Clear route
     */
    clearRoute() {
        if (this.routeLayer) {
            this.routeLayer.remove();
            this.routeLayer = null;
        }
        
        if (this.animationFrame) {
            cancelAnimationFrame(this.animationFrame);
        }
    }
    
    /**
     * Clear everything
     */
    clearAll() {
        this.clearMarkers();
        this.clearRoute();
    }
    
    /**
     * Set map center
     */
    setCenter(lat, lon, zoom = null) {
        if (zoom) {
            this.map.setView([lat, lon], zoom);
        } else {
            this.map.panTo([lat, lon]);
        }
    }
    
    /**
     * Zoom in
     */
    zoomIn() {
        this.map.zoomIn();
    }
    
    /**
     * Zoom out
     */
    zoomOut() {
        this.map.zoomOut();
    }
    
    /**
     * Get current bounds
     */
    getBounds() {
        return this.map.getBounds();
    }
    
    /**
     * Invalidate size (call after container resize)
     */
    invalidateSize() {
        this.map.invalidateSize();
    }
}

// Export for use in other modules
window.MapHandler = MapHandler;
