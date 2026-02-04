"""
Green Route AI - Map Service
Handles geocoding and map API interactions using OpenStreetMap/OSRM.
"""
import requests
from typing import Dict, List, Optional, Tuple
import time


class MapService:
    """
    Service for interacting with map APIs
    Uses free OpenStreetMap services:
    - Nominatim for geocoding (address -> coordinates)
    - OSRM for routing (coordinates -> route)
    """
    
    def __init__(self):
        # Free APIs - no key required
        self.nominatim_url = "https://nominatim.openstreetmap.org"
        self.osrm_url = "https://router.project-osrm.org"
        
        # Headers for API requests
        self.headers = {
            'User-Agent': 'GreenRouteAI/1.0 (Educational Project)'
        }
        
        # Cache for geocoding results
        self.geocode_cache = {}
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 1.0  # seconds
    
    def _rate_limit(self):
        """Ensure we don't exceed API rate limits"""
        current_time = time.time()
        elapsed = current_time - self.last_request_time
        
        if elapsed < self.min_request_interval:
            time.sleep(self.min_request_interval - elapsed)
        
        self.last_request_time = time.time()
    
    def geocode(self, address: str) -> Optional[Dict]:
        """
        Convert address to coordinates using Nominatim
        
        Args:
            address: Location name or address
        
        Returns:
            {
                'lat': 28.6139,
                'lon': 77.2090,
                'display_name': 'Delhi, India',
                'address': {...}
            }
        """
        # Check cache first
        if address.lower() in self.geocode_cache:
            return self.geocode_cache[address.lower()]
        
        try:
            self._rate_limit()
            
            params = {
                'q': address,
                'format': 'json',
                'limit': 1,
                'addressdetails': 1
            }
            
            response = requests.get(
                f"{self.nominatim_url}/search",
                params=params,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data:
                    result = {
                        'lat': float(data[0]['lat']),
                        'lon': float(data[0]['lon']),
                        'display_name': data[0]['display_name'],
                        'address': data[0].get('address', {})
                    }
                    
                    # Cache the result
                    self.geocode_cache[address.lower()] = result
                    
                    return result
            
            return None
            
        except Exception as e:
            print(f"Geocoding error: {e}")
            return None
    
    def reverse_geocode(self, lat: float, lon: float) -> Optional[Dict]:
        """
        Convert coordinates to address
        
        Args:
            lat: Latitude
            lon: Longitude
        
        Returns:
            {
                'display_name': 'Delhi, India',
                'address': {...}
            }
        """
        try:
            self._rate_limit()
            
            params = {
                'lat': lat,
                'lon': lon,
                'format': 'json',
                'addressdetails': 1
            }
            
            response = requests.get(
                f"{self.nominatim_url}/reverse",
                params=params,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    'display_name': data.get('display_name', ''),
                    'address': data.get('address', {})
                }
            
            return None
            
        except Exception as e:
            print(f"Reverse geocoding error: {e}")
            return None
    
    def get_route(self, start_coords: Tuple[float, float], 
                  end_coords: Tuple[float, float],
                  alternatives: bool = True) -> Optional[Dict]:
        """
        Get route between two coordinates using OSRM
        
        Args:
            start_coords: (lat, lon) of starting point
            end_coords: (lat, lon) of destination
            alternatives: Whether to return alternative routes
        
        Returns:
            {
                'routes': [
                    {
                        'distance': 15000,  # meters
                        'duration': 1200,   # seconds
                        'geometry': {...},  # GeoJSON
                        'legs': [...]
                    }
                ],
                'waypoints': [...]
            }
        """
        try:
            # OSRM expects lon,lat format
            start = f"{start_coords[1]},{start_coords[0]}"
            end = f"{end_coords[1]},{end_coords[0]}"
            
            params = {
                'overview': 'full',
                'geometries': 'geojson',
                'alternatives': 'true' if alternatives else 'false',
                'steps': 'true',
                'annotations': 'true'
            }
            
            url = f"{self.osrm_url}/route/v1/driving/{start};{end}"
            
            response = requests.get(
                url,
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('code') == 'Ok':
                    return {
                        'routes': data.get('routes', []),
                        'waypoints': data.get('waypoints', [])
                    }
            
            return None
            
        except Exception as e:
            print(f"Routing error: {e}")
            return None
    
    def get_route_with_waypoints(self, coordinates: List[Tuple[float, float]]) -> Optional[Dict]:
        """
        Get route through multiple waypoints
        
        Args:
            coordinates: List of (lat, lon) tuples
        
        Returns:
            Route data with all waypoints
        """
        if len(coordinates) < 2:
            return None
        
        try:
            # Build coordinate string (lon,lat;lon,lat;...)
            coord_str = ";".join([f"{c[1]},{c[0]}" for c in coordinates])
            
            params = {
                'overview': 'full',
                'geometries': 'geojson',
                'steps': 'true'
            }
            
            url = f"{self.osrm_url}/route/v1/driving/{coord_str}"
            
            response = requests.get(
                url,
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('code') == 'Ok':
                    return {
                        'routes': data.get('routes', []),
                        'waypoints': data.get('waypoints', [])
                    }
            
            return None
            
        except Exception as e:
            print(f"Multi-waypoint routing error: {e}")
            return None
    
    def get_distance_matrix(self, sources: List[Tuple[float, float]], 
                           destinations: List[Tuple[float, float]]) -> Optional[Dict]:
        """
        Get distance/duration matrix between multiple points
        Useful for multi-stop optimization
        
        Args:
            sources: List of source coordinates
            destinations: List of destination coordinates
        
        Returns:
            {
                'distances': [[...], [...]],  # meters
                'durations': [[...], [...]]   # seconds
            }
        """
        try:
            # Combine all coordinates
            all_coords = sources + destinations
            coord_str = ";".join([f"{c[1]},{c[0]}" for c in all_coords])
            
            # Source indices
            source_indices = ";".join([str(i) for i in range(len(sources))])
            # Destination indices
            dest_indices = ";".join([str(i) for i in range(len(sources), len(all_coords))])
            
            params = {
                'sources': source_indices,
                'destinations': dest_indices,
                'annotations': 'distance,duration'
            }
            
            url = f"{self.osrm_url}/table/v1/driving/{coord_str}"
            
            response = requests.get(
                url,
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('code') == 'Ok':
                    return {
                        'distances': data.get('distances', []),
                        'durations': data.get('durations', [])
                    }
            
            return None
            
        except Exception as e:
            print(f"Distance matrix error: {e}")
            return None
    
    def search_places(self, query: str, limit: int = 5, 
                      viewbox: Tuple[float, float, float, float] = None) -> List[Dict]:
        """
        Search for places matching a query
        
        Args:
            query: Search term
            limit: Maximum results
            viewbox: Bounding box (min_lon, min_lat, max_lon, max_lat)
        
        Returns:
            List of matching places
        """
        try:
            self._rate_limit()
            
            params = {
                'q': query,
                'format': 'json',
                'limit': limit,
                'addressdetails': 1
            }
            
            if viewbox:
                params['viewbox'] = ','.join(map(str, viewbox))
                params['bounded'] = 1
            
            response = requests.get(
                f"{self.nominatim_url}/search",
                params=params,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return [{
                    'name': item.get('display_name', ''),
                    'lat': float(item['lat']),
                    'lon': float(item['lon']),
                    'type': item.get('type', ''),
                    'address': item.get('address', {})
                } for item in data]
            
            return []
            
        except Exception as e:
            print(f"Place search error: {e}")
            return []


# Example usage
if __name__ == "__main__":
    service = MapService()
    
    # Geocode locations
    noida = service.geocode("Noida, India")
    delhi = service.geocode("Delhi, India")
    
    if noida and delhi:
        print(f"Noida: {noida['lat']}, {noida['lon']}")
        print(f"Delhi: {delhi['lat']}, {delhi['lon']}")
        
        # Get route
        route = service.get_route(
            (noida['lat'], noida['lon']),
            (delhi['lat'], delhi['lon'])
        )
        
        if route and route['routes']:
            r = route['routes'][0]
            print(f"Distance: {r['distance']/1000:.2f} km")
            print(f"Duration: {r['duration']/60:.1f} minutes")
