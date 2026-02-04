"""
Green Route AI - Routing Service
High-level service that combines all routing functionality.
"""
from typing import Dict, List, Optional, Tuple
from services.enhanced_location_service import EnhancedLocationService as MapService
from services.fuel_calculator import FuelCalculator
from algorithms.optimizer import RouteOptimizer
import math


class RoutingService:
    """
    Main routing service that orchestrates all components.
    
    Features:
    - Location geocoding
    - Route calculation using real map data
    - Fuel and cost estimation
    - Multi-stop optimization
    - Route comparison
    """
    
    def __init__(self):
        self.map_service = MapService()
        self.fuel_calculator = FuelCalculator()
        self.optimizer = RouteOptimizer()
    
    def calculate_route(self, pickup: str, dropoff: str,
                        vehicle_type: str = 'bike',
                        fuel_type: str = 'petrol',
                        mileage: float = None,
                        optimization_mode: str = 'balanced') -> Dict:
        """
        Calculate optimized route between two locations.
        
        Args:
            pickup: Pickup location (address or place name)
            dropoff: Drop-off location
            vehicle_type: Type of delivery vehicle
            fuel_type: Fuel type used
            mileage: Custom mileage (optional)
            optimization_mode: 'shortest', 'fastest', 'eco', 'balanced'
        
        Returns:
            Complete route data with all metrics
        """
        try:
            # Geocode locations
            print(f"Geocoding pickup: {pickup}")
            pickup_coords = self.map_service.geocode(pickup)
            print(f"Pickup result: {pickup_coords}")
            
            print(f"Geocoding dropoff: {dropoff}")
            dropoff_coords = self.map_service.geocode(dropoff)
            print(f"Dropoff result: {dropoff_coords}")
            
            if not pickup_coords:
                return {
                    'success': False,
                    'error': f'Could not find pickup location: "{pickup}". Please try a different address.'
                }
            
            if not dropoff_coords:
                return {
                    'success': False,
                    'error': f'Could not find dropoff location: "{dropoff}". Please try a different address.'
                }
        except Exception as e:
            print(f"Geocoding error: {e}")
            return {
                'success': False,
                'error': f'Error finding locations: {str(e)}'
            }
        
        try:
            # Get route from OSRM
            print(f"Getting route from ({pickup_coords['lat']}, {pickup_coords['lon']}) to ({dropoff_coords['lat']}, {dropoff_coords['lon']})")
            route_data = self.map_service.get_route(
                (pickup_coords['lat'], pickup_coords['lon']),
                (dropoff_coords['lat'], dropoff_coords['lon']),
                alternatives=True
            )
            print(f"Route data received: {bool(route_data)}")
            
            if not route_data or not route_data.get('routes'):
                # Fallback: calculate straight line distance and create simple route
                distance_km = self._calculate_straight_line_distance(
                    pickup_coords['lat'], pickup_coords['lon'],
                    dropoff_coords['lat'], dropoff_coords['lon']
                )
                print(f"Using fallback calculation, distance: {distance_km} km")
                return self._create_fallback_route(pickup_coords, dropoff_coords, distance_km, vehicle_type, fuel_type, mileage)
        except Exception as e:
            print(f"Routing error: {e}")
            # Fallback calculation
            try:
                distance_km = self._calculate_straight_line_distance(
                    pickup_coords['lat'], pickup_coords['lon'],
                    dropoff_coords['lat'], dropoff_coords['lon']
                )
                return self._create_fallback_route(pickup_coords, dropoff_coords, distance_km, vehicle_type, fuel_type, mileage)
            except Exception as fallback_error:
                return {
                    'success': False,
                    'error': f'Could not calculate route: {str(fallback_error)}'
                }
        
        # Process routes
        routes = []
        for i, route in enumerate(route_data['routes']):
            distance_km = route['distance'] / 1000  # Convert to km
            duration_seconds = route['duration']
            duration_minutes = duration_seconds / 60
            
            # Calculate average speed for traffic estimation
            avg_speed = (distance_km / (duration_minutes / 60)) if duration_minutes > 0 else 40
            traffic_factor = 1.0 if avg_speed >= 35 else (35 / avg_speed)
            
            # Calculate fuel metrics
            fuel_data = self.fuel_calculator.calculate(
                distance=distance_km,
                vehicle_type=vehicle_type,
                fuel_type=fuel_type,
                mileage=mileage,
                traffic_factor=traffic_factor
            )
            
            # Calculate delivery cost
            delivery_cost = self.fuel_calculator.estimate_delivery_cost(
                distance=distance_km,
                vehicle_type=vehicle_type,
                fuel_type=fuel_type
            )
            
            # Get route geometry for map display
            geometry = route.get('geometry', {})
            coordinates = geometry.get('coordinates', [])
            
            # Convert coordinates from [lon, lat] to [lat, lon] for Leaflet
            path_coordinates = [[coord[1], coord[0]] for coord in coordinates]
            
            # Generate route name
            route_names = ['Recommended Route', 'Alternative Route 1', 'Alternative Route 2']
            route_name = route_names[i] if i < len(route_names) else f'Route {i+1}'
            
            routes.append({
                'name': route_name,
                'distance': round(distance_km, 2),
                'distance_formatted': f"{distance_km:.1f} km",
                'duration': round(duration_minutes, 1),
                'duration_formatted': self._format_duration(duration_minutes),
                'avg_speed': round(avg_speed, 1),
                'traffic_factor': round(traffic_factor, 2),
                'fuel': fuel_data,
                'delivery_cost': delivery_cost,
                'geometry': path_coordinates,
                'steps': self._extract_steps(route.get('legs', []))
            })
        
        # Select best route based on optimization mode
        best_route = self._select_best_route(routes, optimization_mode)
        
        return {
            'success': True,
            'pickup': {
                'query': pickup,
                'name': pickup_coords['display_name'],
                'lat': pickup_coords['lat'],
                'lon': pickup_coords['lon']
            },
            'dropoff': {
                'query': dropoff,
                'name': dropoff_coords['display_name'],
                'lat': dropoff_coords['lat'],
                'lon': dropoff_coords['lon']
            },
            'vehicle': {
                'type': vehicle_type,
                'fuel_type': fuel_type,
                'mileage': mileage or self.fuel_calculator.vehicle_mileage.get(vehicle_type, 15)
            },
            'optimization_mode': optimization_mode,
            'best_route': best_route,
            'all_routes': routes,
            'summary': self._generate_summary(best_route)
        }
    
    def calculate_multi_stop_route(self, origin: str, stops: List[str],
                                   return_to_origin: bool = False,
                                   vehicle_type: str = 'bike',
                                   fuel_type: str = 'petrol',
                                   mileage: float = None) -> Dict:
        """
        Calculate optimized route for multiple delivery stops.
        
        Args:
            origin: Starting location (warehouse/hub)
            stops: List of delivery locations
            return_to_origin: Whether to return to start
            vehicle_type: Type of vehicle
            fuel_type: Fuel type
            mileage: Custom mileage
        
        Returns:
            Optimized multi-stop route data
        """
        # Geocode all locations
        origin_coords = self.map_service.geocode(origin)
        if not origin_coords:
            return {
                'success': False,
                'error': f'Could not find origin location: {origin}'
            }
        
        stop_data = []
        for stop in stops:
            coords = self.map_service.geocode(stop)
            if coords:
                stop_data.append({
                    'query': stop,
                    'name': coords['display_name'],
                    'lat': coords['lat'],
                    'lon': coords['lon']
                })
            else:
                return {
                    'success': False,
                    'error': f'Could not find location: {stop}'
                }
        
        # Build coordinate list for optimization
        all_coords = [(origin_coords['lat'], origin_coords['lon'])]
        all_coords.extend([(s['lat'], s['lon']) for s in stop_data])
        
        if return_to_origin:
            all_coords.append((origin_coords['lat'], origin_coords['lon']))
        
        # Get optimized route through all points
        route_data = self.map_service.get_route_with_waypoints(all_coords)
        
        if not route_data or not route_data.get('routes'):
            return {
                'success': False,
                'error': 'Could not calculate multi-stop route.'
            }
        
        route = route_data['routes'][0]
        total_distance_km = route['distance'] / 1000
        total_duration_minutes = route['duration'] / 60
        
        # Calculate fuel for entire trip
        fuel_data = self.fuel_calculator.calculate(
            distance=total_distance_km,
            vehicle_type=vehicle_type,
            fuel_type=fuel_type,
            mileage=mileage
        )
        
        delivery_cost = self.fuel_calculator.estimate_delivery_cost(
            distance=total_distance_km,
            vehicle_type=vehicle_type,
            fuel_type=fuel_type
        )
        
        # Get full route geometry
        geometry = route.get('geometry', {})
        coordinates = geometry.get('coordinates', [])
        path_coordinates = [[coord[1], coord[0]] for coord in coordinates]
        
        # Process each leg (segment between stops)
        legs = []
        for i, leg in enumerate(route.get('legs', [])):
            leg_distance = leg['distance'] / 1000
            leg_duration = leg['duration'] / 60
            
            legs.append({
                'from': origin if i == 0 else stops[i-1],
                'to': stops[i] if i < len(stops) else origin,
                'distance': round(leg_distance, 2),
                'duration': round(leg_duration, 1),
                'duration_formatted': self._format_duration(leg_duration)
            })
        
        return {
            'success': True,
            'origin': {
                'query': origin,
                'name': origin_coords['display_name'],
                'lat': origin_coords['lat'],
                'lon': origin_coords['lon']
            },
            'stops': stop_data,
            'return_to_origin': return_to_origin,
            'optimized_order': [origin] + stops + ([origin] if return_to_origin else []),
            'total_distance': round(total_distance_km, 2),
            'total_distance_formatted': f"{total_distance_km:.1f} km",
            'total_duration': round(total_duration_minutes, 1),
            'total_duration_formatted': self._format_duration(total_duration_minutes),
            'fuel': fuel_data,
            'delivery_cost': delivery_cost,
            'geometry': path_coordinates,
            'legs': legs,
            'vehicle': {
                'type': vehicle_type,
                'fuel_type': fuel_type,
                'mileage': mileage or self.fuel_calculator.vehicle_mileage.get(vehicle_type, 15)
            }
        }
    
    def search_location(self, query: str) -> List[Dict]:
        """Search for locations matching a query"""
        results = self.map_service.search_places(query, limit=5)
        return results
    
    def _format_duration(self, minutes: float) -> str:
        """Format duration in minutes to readable string"""
        if minutes < 60:
            return f"{int(minutes)} min"
        else:
            hours = int(minutes // 60)
            mins = int(minutes % 60)
            if mins == 0:
                return f"{hours} hr"
            return f"{hours} hr {mins} min"
    
    def _extract_steps(self, legs: list) -> List[Dict]:
        """Extract turn-by-turn directions from route legs"""
        steps = []
        for leg in legs:
            for step in leg.get('steps', []):
                maneuver = step.get('maneuver', {})
                steps.append({
                    'instruction': maneuver.get('instruction', step.get('name', '')),
                    'distance': round(step.get('distance', 0) / 1000, 2),
                    'duration': round(step.get('duration', 0) / 60, 1)
                })
        return steps
    
    def _select_best_route(self, routes: list, mode: str) -> Dict:
        """Select best route based on optimization mode"""
        if not routes:
            return None
        
        if mode == 'shortest':
            return min(routes, key=lambda r: r['distance'])
        elif mode == 'fastest':
            return min(routes, key=lambda r: r['duration'])
        elif mode == 'eco':
            return min(routes, key=lambda r: r['fuel']['co2_emissions'])
        else:  # balanced
            # Score based on multiple factors
            for route in routes:
                route['score'] = (
                    (1 / route['distance']) * 0.4 +
                    (1 / route['duration']) * 0.3 +
                    (1 / max(route['fuel']['fuel_cost'], 1)) * 0.3
                )
            return max(routes, key=lambda r: r.get('score', 0))
    
    def _generate_summary(self, route: Dict) -> Dict:
        """Generate a human-readable summary of the route"""
        if not route:
            return {}
        
        return {
            'headline': f"Best route: {route['distance_formatted']} in {route['duration_formatted']}",
            'fuel_info': f"Fuel needed: {route['fuel']['fuel_required']} {route['fuel']['fuel_unit']} ({route['fuel']['fuel_cost_formatted']})",
            'eco_info': f"CO₂ emissions: {route['fuel']['co2_emissions']} kg",
            'cost_info': f"Total delivery cost: {route['delivery_cost']['total_cost_formatted']}",
            'efficiency': route['fuel']['efficiency_rating']
        }


# Example usage
if __name__ == "__main__":
    service = RoutingService()
    
    # Calculate a route
    result = service.calculate_route(
        pickup="Noida Sector 62, India",
        dropoff="Connaught Place, Delhi, India",
        vehicle_type='bike',
        fuel_type='petrol',
        optimization_mode='balanced'
    )
    
    if result['success']:
        print("Route Calculated Successfully!")
        print(f"\nPickup: {result['pickup']['name']}")
        print(f"Dropoff: {result['dropoff']['name']}")
        print(f"\n{result['summary']['headline']}")
        print(result['summary']['fuel_info'])
        print(result['summary']['eco_info'])
        print(result['summary']['cost_info'])
    else:
        print(f"Error: {result['error']}")
    
    def _calculate_straight_line_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate straight-line distance between two points in kilometers"""
        import math
        
        # Convert degrees to radians
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        
        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Earth's radius in kilometers
        r = 6371
        return r * c
    
    def _create_fallback_route(self, pickup_coords: Dict, dropoff_coords: Dict, 
                              distance_km: float, vehicle_type: str, fuel_type: str, mileage: float) -> Dict:
        """Create a fallback route when API routing fails"""
        # Estimate time (assuming average speed based on vehicle type)
        speeds = {
            'bike': 40,      # km/h
            'car': 50,       # km/h  
            'truck': 35,     # km/h
            'scooter': 35    # km/h
        }
        
        avg_speed = speeds.get(vehicle_type, 40)
        estimated_time_hours = distance_km / avg_speed
        
        # Calculate fuel and costs
        fuel_data = self.fuel_calculator.calculate_fuel(
            distance_km=distance_km,
            vehicle_type=vehicle_type,
            fuel_type=fuel_type,
            mileage=mileage
        )
        
        return {
            'success': True,
            'pickup': {
                'name': "Pickup Location",
                'coordinates': {'lat': pickup_coords['lat'], 'lng': pickup_coords.get('lng', pickup_coords.get('lon'))}
            },
            'dropoff': {
                'name': "Dropoff Location",
                'coordinates': {'lat': dropoff_coords['lat'], 'lng': dropoff_coords.get('lng', dropoff_coords.get('lon'))}
            },
            'route': {
                'distance_km': round(distance_km, 2),
                'duration_hours': round(estimated_time_hours, 2),
                'distance_text': f"{distance_km:.1f} km",
                'duration_text': f"{int(estimated_time_hours)}h {int((estimated_time_hours % 1) * 60)}m",
                'polyline': []  # No detailed route available
            },
            'fuel': fuel_data,
            'summary': {
                'headline': f"📦 Route: {distance_km:.1f}km in {int(estimated_time_hours)}h {int((estimated_time_hours % 1) * 60)}m",
                'fuel_info': f"⛽ Fuel needed: {fuel_data['liters']:.2f}L",
                'cost_info': f"💰 Total cost: ₹{fuel_data['cost']:.2f}",
                'eco_info': f"🌱 CO2 emissions: {fuel_data.get('co2_kg', 0):.2f}kg"
            },
            'alternatives': [],
            'optimization_applied': 'straight_line_fallback'
        }
