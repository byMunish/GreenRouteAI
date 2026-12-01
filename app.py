"""
Green Route AI - Main Flask Application
==========================================
Smart Route & Fuel Optimization for Delivery Services in India

This is the main backend application that handles:
- Web page routing (index, about)
- Location search and geocoding APIs
- Route calculation with traffic awareness
- Fuel consumption calculations
- Multi-stop route optimization

Technologies:
- Flask: Web framework
- CORS: Cross-origin resource sharing for API access
- Free APIs: Nominatim, Photon, OSRM, OpenRouteService

Author: codewithmishu
License: MIT
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from services.india_location_service import IndiaLocationService
from services.fuel_calculator import FuelCalculator
from config import Config
import os

# ==================== APPLICATION INITIALIZATION ====================

# Initialize Flask app with configuration
app = Flask(__name__)
app.config.from_object(Config)

# Enable CORS to allow API access from different domains
# Enable CORS to allow API access from different domains
CORS(app)

# ==================== SERVICE INITIALIZATION ====================

# Initialize location service for geocoding and routing
location_service = IndiaLocationService()

# Initialize fuel calculator for consumption estimates
fuel_calculator = FuelCalculator()


# ==================== WEB ROUTES ====================

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html', config=Config)


@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')


# ==================== LOCATION API ROUTES ====================

@app.route('/api/search')
def search_places():
    """
    Search for places in India
    
    Query params:
    - q: Search query (required)
    - limit: Max results (default 5)
    
    Returns:
    {
        "success": true,
        "results": [
            {
                "name": "Hamirpur, Himachal Pradesh, India",
                "lat": 31.68,
                "lon": 76.52,
                "type": "City"
            }
        ]
    }
    """
    try:
        query = request.args.get('q', '').strip()
        limit = min(request.args.get('limit', 5, type=int), 10)
        
        if not query or len(query) < 2:
            return jsonify({
                'success': False,
                'error': 'Query must be at least 2 characters'
            }), 400
        
        print(f"🔍 Searching for: '{query}' (limit: {limit})")
        
        results = location_service.search_places(query, limit=limit)
        
        print(f"✅ Found {len(results)} results")
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results)
        })
        
    except Exception as e:
        print(f"❌ Search error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/geocode')
def geocode():
    """
    Convert address to coordinates
    
    Query params:
    - address: Address to geocode (required)
    
    Returns:
    {
        "success": true,
        "result": {
            "lat": 28.6139,
            "lon": 77.2090,
            "display_name": "New Delhi, Delhi, India"
        }
    }
    """
    try:
        address = request.args.get('address', '').strip()
        
        if not address:
            return jsonify({
                'success': False,
                'error': 'Address parameter is required'
            }), 400
        
        print(f"📍 Geocoding: '{address}'")
        
        result = location_service.geocode(address)
        
        if result:
            print(f"✅ Geocoded to: {result['lat']}, {result['lon']}")
            return jsonify({
                'success': True,
                'result': result
            })
        else:
            print(f"⚠️ Location not found: '{address}'")
            return jsonify({
                'success': False,
                'error': 'Location not found'
            }), 404
            
    except Exception as e:
        print(f"❌ Geocode error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/reverse-geocode')
def reverse_geocode():
    """
    Convert coordinates to address
    
    Query params:
    - lat: Latitude (required)
    - lng: Longitude (required)
    
    Returns:
    {
        "success": true,
        "address": "Connaught Place, New Delhi, Delhi, India",
        "components": {...}
    }
    """
    try:
        lat = request.args.get('lat', type=float)
        lng = request.args.get('lng', type=float)
        
        if lat is None or lng is None:
            return jsonify({
                'success': False,
                'error': 'lat and lng parameters are required'
            }), 400
        
        print(f"📍 Reverse geocoding: {lat}, {lng}")
        
        result = location_service.reverse_geocode(lat, lng)
        
        if result:
            print(f"✅ Address: {result['address']}")
            return jsonify({
                'success': True,
                'address': result['address'],
                'display_name': result['display_name'],
                'components': result['components'],
                'coordinates': {'lat': lat, 'lng': lng}
            })
        else:
            print(f"⚠️ Address not found for: {lat}, {lng}")
            return jsonify({
                'success': False,
                'error': 'Address not found for these coordinates'
            }), 404
            
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': 'Invalid coordinates provided'
        }), 400
    except Exception as e:
        print(f"❌ Reverse geocode error: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== ROUTE API ROUTES ====================

@app.route('/api/route', methods=['POST'])
def calculate_route():
    """
    Calculate route between two locations
    
    Request JSON:
    {
        "pickup": "Hamirpur, HP",
        "dropoff": "Shimla, HP",
        "vehicle_type": "bike",
        "fuel_type": "petrol",
        "mileage": 45,
        "optimization_mode": "balanced"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'JSON body required'
            }), 400
        
        pickup = data.get('pickup', '').strip()
        dropoff = data.get('dropoff', '').strip()
        
        if not pickup or not dropoff:
            return jsonify({
                'success': False,
                'error': 'Pickup and dropoff locations are required'
            }), 400
        
        print(f"🚗 Calculating route: {pickup} → {dropoff}")
        
        # Geocode locations
        pickup_loc = location_service.geocode(pickup)
        if not pickup_loc:
            return jsonify({
                'success': False,
                'error': f'Could not find pickup location: {pickup}'
            }), 404
        
        dropoff_loc = location_service.geocode(dropoff)
        if not dropoff_loc:
            return jsonify({
                'success': False,
                'error': f'Could not find dropoff location: {dropoff}'
            }), 404
        
        print(f"📍 Pickup: {pickup_loc['lat']}, {pickup_loc['lon']}")
        print(f"📍 Dropoff: {dropoff_loc['lat']}, {dropoff_loc['lon']}")
        
        # Get optimization preference
        use_traffic = data.get('use_traffic', True)
        
        # Get route with traffic if enabled
        if use_traffic:
            print("🚦 Calculating traffic-aware route...")
            route = location_service.get_route_with_traffic(
                (pickup_loc['lat'], pickup_loc['lon']),
                (dropoff_loc['lat'], dropoff_loc['lon'])
            )
        else:
            route = location_service.get_route(
                (pickup_loc['lat'], pickup_loc['lon']),
                (dropoff_loc['lat'], dropoff_loc['lon'])
            )
        
        if not route:
            return jsonify({
                'success': False,
                'error': 'Could not calculate route between these locations'
            }), 400
        
        # Get traffic information
        traffic_info = location_service.get_traffic_info(route['coordinates'])
        
        # Calculate fuel costs
        vehicle_type = data.get('vehicle_type', 'bike')
        fuel_type = data.get('fuel_type', 'petrol')
        mileage = data.get('mileage')
        
        fuel_data = fuel_calculator.calculate(
            distance=route['distance'],
            vehicle_type=vehicle_type,
            fuel_type=fuel_type,
            mileage=mileage
        )
        
        print(f"✅ Route calculated: {route['distance']:.2f} km, {route['duration']:.0f} min")
        if route.get('has_traffic_data'):
            print(f"🚦 Traffic status: {route.get('traffic_status', 'unknown')}")
        
        return jsonify({
            'success': True,
            'route': {
                'distance': round(route['distance'], 2),
                'duration': round(route['duration'], 0),
                'base_duration': round(route.get('base_duration', route['duration']), 0),
                'coordinates': route['coordinates'],
                'instructions': route.get('instructions', []),
                'summary': route.get('summary', ''),
                'traffic_status': route.get('traffic_status', traffic_info.get('status')),
                'traffic_level': traffic_info.get('level', 1),
                'traffic_description': traffic_info.get('description', ''),
                'has_traffic_data': route.get('has_traffic_data', False),
                'alternatives': route.get('alternatives', [])
            },
            'locations': {
                'pickup': {
                    'name': pickup_loc['display_name'],
                    'lat': pickup_loc['lat'],
                    'lon': pickup_loc['lon']
                },
                'dropoff': {
                    'name': dropoff_loc['display_name'],
                    'lat': dropoff_loc['lat'],
                    'lon': dropoff_loc['lon']
                }
            },
            'fuel': fuel_data,
            'optimization': data.get('optimization_mode', 'balanced')
        })
        
    except Exception as e:
        print(f"❌ Route calculation error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/multi-route', methods=['POST'])
def calculate_multi_route():
    """
    Calculate optimized route for multiple delivery stops
    
    Request JSON:
    {
        "origin": "Warehouse, Delhi",
        "stops": ["Customer 1, Noida", "Customer 2, Gurgaon"],
        "return_to_origin": true,
        "vehicle_type": "van",
        "fuel_type": "diesel"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'JSON body required'
            }), 400
        
        origin = data.get('origin', '').strip()
        stops = data.get('stops', [])
        
        if not origin or not stops:
            return jsonify({
                'success': False,
                'error': 'Origin and at least one stop are required'
            }), 400
        
        print(f"🚚 Multi-stop route: {origin} → {len(stops)} stops")
        
        # Geocode origin
        origin_loc = location_service.geocode(origin)
        if not origin_loc:
            return jsonify({
                'success': False,
                'error': f'Could not find origin: {origin}'
            }), 404
        
        # Geocode all stops
        stop_locations = []
        for stop in stops:
            stop_loc = location_service.geocode(stop.strip())
            if not stop_loc:
                return jsonify({
                    'success': False,
                    'error': f'Could not find stop: {stop}'
                }), 404
            stop_locations.append({
                'name': stop_loc['display_name'],
                'lat': stop_loc['lat'],
                'lon': stop_loc['lon'],
                'original': stop
            })
        
        # Build waypoints list
        waypoints = [(origin_loc['lat'], origin_loc['lon'])]
        for stop in stop_locations:
            waypoints.append((stop['lat'], stop['lon']))
        
        # Add return to origin if requested
        if data.get('return_to_origin', False):
            waypoints.append((origin_loc['lat'], origin_loc['lon']))
        
        # Get multi-stop route
        route = location_service.get_multi_stop_route(waypoints)
        
        if not route:
            return jsonify({
                'success': False,
                'error': 'Could not calculate multi-stop route'
            }), 400
        
        # Calculate fuel costs
        fuel_data = fuel_calculator.calculate(
            distance=route['distance'],
            vehicle_type=data.get('vehicle_type', 'van'),
            fuel_type=data.get('fuel_type', 'diesel'),
            mileage=data.get('mileage')
        )
        
        print(f"✅ Multi-stop route: {route['distance']:.2f} km, {route['duration']:.0f} min")
        
        return jsonify({
            'success': True,
            'route': {
                'distance': round(route['distance'], 2),
                'duration': round(route['duration'], 0),
                'coordinates': route['coordinates'],
                'legs': route.get('legs', []),
                'waypoint_order': route.get('waypoint_order', [])
            },
            'origin': {
                'name': origin_loc['display_name'],
                'lat': origin_loc['lat'],
                'lon': origin_loc['lon']
            },
            'stops': stop_locations,
            'return_to_origin': data.get('return_to_origin', False),
            'fuel': fuel_data
        })
        
    except Exception as e:
        print(f"❌ Multi-route error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== FUEL API ROUTES ====================

@app.route('/api/fuel/calculate', methods=['POST'])
def calculate_fuel():
    """
    Calculate fuel consumption and cost
    
    Request JSON:
    {
        "distance": 25,
        "vehicle_type": "bike",
        "fuel_type": "petrol",
        "mileage": 45
    }
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('distance'):
            return jsonify({
                'success': False,
                'error': 'Distance is required'
            }), 400
        
        result = fuel_calculator.calculate(
            distance=data['distance'],
            vehicle_type=data.get('vehicle_type', 'bike'),
            fuel_type=data.get('fuel_type', 'petrol'),
            mileage=data.get('mileage')
        )
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/fuel/prices')
def get_fuel_prices():
    """Get current fuel prices in India"""
    try:
        prices = fuel_calculator.get_fuel_prices()
        return jsonify({
            'success': True,
            'data': prices
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/config')
def get_config():
    """Get application configuration"""
    return jsonify({
        'success': True,
        'data': {
            'vehicle_types': ['bike', 'scooter', 'car', 'van', 'truck', 'auto'],
            'fuel_types': ['petrol', 'diesel', 'cng', 'electric'],
            'optimization_modes': ['shortest', 'fastest', 'eco', 'balanced'],
            'default_mileage': {
                'bike': 45,
                'scooter': 50,
                'car': 15,
                'van': 10,
                'truck': 6,
                'auto': 25
            }
        }
    })


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Resource not found'
    }), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


# ==================== MAIN ====================

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║   🌿 GREEN ROUTE AI - Smart Route Optimization 🌿            ║
    ║                                                               ║
    ║   🇮🇳 Optimized for India - Free & Accurate Location Services ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    print(f"  🚀 Server: http://localhost:{port}")
    print(f"  📍 APIs: Search, Geocode, Reverse Geocode, Routing")
    print(f"  🔧 Debug: {'ON' if debug else 'OFF'}")
    print()
    
    app.run(host='0.0.0.0', port=port, debug=debug, threaded=True)
