"""
Green Route AI - Google Maps Service
Handles geocoding and map API interactions using Google Maps API.
"""
import requests
from typing import Dict, List, Optional, Tuple
import time
from config import Config


class MapService:
    """
    Service for interacting with Google Maps APIs
    Uses Google Maps services:
    - Geocoding API for address <-> coordinates conversion
    - Directions API for routing
    - Places API for location search
    """
    
    def __init__(self):
        # Google Maps API configuration
        self.api_key = Config.GOOGLE_MAPS_API_KEY
        self.geocoding_url = "https://maps.googleapis.com/maps/api/geocode/json"
        self.directions_url = "https://maps.googleapis.com/maps/api/directions/json"
        self.places_url = "https://maps.googleapis.com/maps/api/place"
        
        # Cache for geocoding results
        self.geocode_cache = {}
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.1  # Google has higher rate limits
    
    def _rate_limit(self):
        """Ensure we don't exceed API rate limits"""
        current_time = time.time()
        elapsed = current_time - self.last_request_time
        
        if elapsed < self.min_request_interval:
            time.sleep(self.min_request_interval - elapsed)
        
        self.last_request_time = time.time()
    
    def geocode(self, address: str) -> Optional[Dict]:
        """
        Convert address to coordinates using Google Geocoding API
        
        Args:
            address: Location name or address
        
        Returns:
            {
                'lat': 28.6139,
                'lng': 77.2090,
                'formatted_address': 'New Delhi, Delhi, India',
                'place_id': 'ChIJLbZ-NFv9DDkRzk0gTkm3wlI'
            }
        """
        # Check cache first
        if address.lower() in self.geocode_cache:
            return self.geocode_cache[address.lower()]
        
        try:
            self._rate_limit()
            
            params = {
                'address': address,
                'key': self.api_key,
                'region': 'in'  # Bias results towards India
            }
            
            response = requests.get(
                self.geocoding_url,
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data['status'] == 'OK' and data['results']:
                    result = data['results'][0]
                    location = result['geometry']['location']
                    
                    geocode_result = {
                        'lat': location['lat'],
                        'lng': location['lng'],
                        'formatted_address': result['formatted_address'],
                        'place_id': result.get('place_id', ''),
                        'components': result.get('address_components', [])
                    }
                    
                    # Cache the result
                    self.geocode_cache[address.lower()] = geocode_result
                    return geocode_result
                    
        except Exception as e:
            print(f"Geocoding error for '{address}': {e}")
        
        return None
    
    def reverse_geocode(self, lat: float, lng: float) -> Optional[str]:
        """
        Convert coordinates to address using Google Geocoding API
        
        Args:
            lat: Latitude
            lng: Longitude
            
        Returns:
            Formatted address string
        """
        try:
            self._rate_limit()
            
            params = {
                'latlng': f"{lat},{lng}",
                'key': self.api_key,
                'result_type': 'street_address|premise|subpremise'
            }
            
            response = requests.get(
                self.geocoding_url,
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data['status'] == 'OK' and data['results']:
                    return data['results'][0]['formatted_address']
                    
        except Exception as e:
            print(f"Reverse geocoding error for ({lat}, {lng}): {e}")
        
        return None
    
    def get_route(self, start_coords: Tuple[float, float], 
                  end_coords: Tuple[float, float]) -> Optional[Dict]:
        """
        Get route between two points using Google Directions API
        
        Args:
            start_coords: (lat, lng) of start point
            end_coords: (lat, lng) of end point
            
        Returns:
            Route data with distance, duration, and polyline
        """
        try:
            self._rate_limit()
            
            start_lat, start_lng = start_coords
            end_lat, end_lng = end_coords
            
            params = {
                'origin': f"{start_lat},{start_lng}",
                'destination': f"{end_lat},{end_lng}",
                'key': self.api_key,
                'units': 'metric',
                'traffic_model': 'best_guess',
                'departure_time': 'now'
            }
            
            response = requests.get(
                self.directions_url,
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data['status'] == 'OK' and data['routes']:
                    route = data['routes'][0]
                    leg = route['legs'][0]
                    
                    return {
                        'distance': leg['distance']['value'],  # meters
                        'duration': leg['duration']['value'],  # seconds
                        'distance_text': leg['distance']['text'],
                        'duration_text': leg['duration']['text'],
                        'polyline': route['overview_polyline']['points'],
                        'start_address': leg['start_address'],
                        'end_address': leg['end_address'],
                        'steps': leg['steps']
                    }
                    
        except Exception as e:
            print(f"Routing error: {e}")
        
        return None
    
    def get_multi_stop_route(self, coordinates: List[Tuple[float, float]]) -> Optional[Dict]:
        """
        Get optimized route for multiple stops using Google Directions API
        
        Args:
            coordinates: List of (lat, lng) tuples for all stops
            
        Returns:
            Route data with total distance, duration, and waypoints
        """
        if len(coordinates) < 2:
            return None
            
        try:
            self._rate_limit()
            
            origin = f"{coordinates[0][0]},{coordinates[0][1]}"
            destination = f"{coordinates[-1][0]},{coordinates[-1][1]}"
            
            # Middle points as waypoints
            waypoints = []
            for lat, lng in coordinates[1:-1]:
                waypoints.append(f"{lat},{lng}")
            
            params = {
                'origin': origin,
                'destination': destination,
                'key': self.api_key,
                'units': 'metric',
                'optimize': 'true',  # Optimize waypoint order
                'traffic_model': 'best_guess',
                'departure_time': 'now'
            }
            
            if waypoints:
                params['waypoints'] = 'optimize:true|' + '|'.join(waypoints)
            
            response = requests.get(
                self.directions_url,
                params=params,
                timeout=20
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data['status'] == 'OK' and data['routes']:
                    route = data['routes'][0]
                    
                    total_distance = 0
                    total_duration = 0
                    
                    for leg in route['legs']:
                        total_distance += leg['distance']['value']
                        total_duration += leg['duration']['value']
                    
                    return {
                        'total_distance': total_distance,  # meters
                        'total_duration': total_duration,  # seconds
                        'distance_text': f"{total_distance/1000:.1f} km",
                        'duration_text': f"{total_duration//3600}h {(total_duration%3600)//60}m",
                        'polyline': route['overview_polyline']['points'],
                        'waypoint_order': route.get('waypoint_order', []),
                        'legs': route['legs']
                    }
                    
        except Exception as e:
            print(f"Multi-stop routing error: {e}")
        
        return None
    
    def search_places(self, query: str, location: Optional[Tuple[float, float]] = None) -> List[Dict]:
        """
        Search for places using Google Places API
        
        Args:
            query: Search query
            location: Optional (lat, lng) to bias results
            
        Returns:
            List of place results
        """
        try:
            self._rate_limit()
            
            params = {
                'query': query,
                'key': self.api_key,
                'fields': 'place_id,name,formatted_address,geometry'
            }
            
            if location:
                lat, lng = location
                params['location'] = f"{lat},{lng}"
                params['radius'] = 50000  # 50km radius
            
            response = requests.get(
                f"{self.places_url}/textsearch/json",
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data['status'] == 'OK':
                    return data.get('results', [])
                    
        except Exception as e:
            print(f"Places search error: {e}")
        
        return []
    
    def get_distance_matrix(self, origins: List[Tuple[float, float]], 
                          destinations: List[Tuple[float, float]]) -> Optional[Dict]:
        """
        Get distance matrix between multiple origins and destinations
        
        Args:
            origins: List of (lat, lng) origin points
            destinations: List of (lat, lng) destination points
            
        Returns:
            Distance matrix data
        """
        try:
            self._rate_limit()
            
            origin_str = '|'.join([f"{lat},{lng}" for lat, lng in origins])
            dest_str = '|'.join([f"{lat},{lng}" for lat, lng in destinations])
            
            params = {
                'origins': origin_str,
                'destinations': dest_str,
                'key': self.api_key,
                'units': 'metric',
                'traffic_model': 'best_guess',
                'departure_time': 'now'
            }
            
            response = requests.get(
                "https://maps.googleapis.com/maps/api/distancematrix/json",
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data['status'] == 'OK':
                    return data
                    
        except Exception as e:
            print(f"Distance matrix error: {e}")
        
        return None