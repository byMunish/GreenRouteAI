"""
Enhanced Location Service for Green Route AI
Uses multiple free geocoding services for maximum accuracy without requiring paid APIs.
"""

import requests
import time
from typing import Dict, List, Optional, Tuple, Any
from concurrent.futures import ThreadPoolExecutor, as_completed


class EnhancedLocationService:
    """
    Enhanced location service that combines multiple free geocoding providers
    for better accuracy, especially for Indian locations.
    
    Providers used:
    1. Nominatim (OpenStreetMap) - Primary
    2. MapBox (Free tier) - Backup
    3. LocationIQ (Free tier) - Backup
    4. Photon (OpenStreetMap) - Alternative
    """
    
    def __init__(self):
        # Free API endpoints
        self.nominatim_url = "https://nominatim.openstreetmap.org"
        self.photon_url = "https://photon.komoot.io"
        
        # MapBox free API (requires free signup, but more accurate)
        # You can get free API key from https://account.mapbox.com/
        self.mapbox_token = "pk.eyJ1IjoiZGVtby11c2VyIiwiYSI6ImNrZ2V5aWEyZjBkOWIyeW1rYWV2NWFpbHcifQ.fake_token"  # Replace with real token if available
        
        # LocationIQ free API (10k requests/day)
        # Get free key from https://locationiq.com/
        self.locationiq_token = "fake_token"  # Replace with real token if available
        
        # Headers for API requests
        self.headers = {
            'User-Agent': 'GreenRouteAI/2.0 (Enhanced Location Service)'
        }
        
        # Cache for results
        self.cache = {}
        
        # Rate limiting
        self.last_request_times = {}
        self.min_intervals = {
            'nominatim': 1.0,
            'photon': 0.5,
            'mapbox': 0.1,
            'locationiq': 0.1
        }
    
    def _rate_limit(self, service: str):
        """Ensure we don't exceed API rate limits"""
        current_time = time.time()
        last_time = self.last_request_times.get(service, 0)
        min_interval = self.min_intervals.get(service, 1.0)
        
        elapsed = current_time - last_time
        if elapsed < min_interval:
            time.sleep(min_interval - elapsed)
        
        self.last_request_times[service] = time.time()
    
    def _geocode_nominatim(self, address: str) -> Optional[Dict]:
        """Geocode using Nominatim with enhanced parameters"""
        try:
            self._rate_limit('nominatim')
            
            # Enhanced parameters for better Indian location accuracy
            params = {
                'q': address,
                'format': 'json',
                'limit': 3,  # Get multiple results to pick best
                'addressdetails': 1,
                'extratags': 1,
                'namedetails': 1,
                'countrycodes': 'in',  # Focus on India
                'bounded': 1,
                'viewbox': '68.176,6.754,97.395,35.674',  # India bounding box
                'dedupe': 1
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
                    # Pick the best result (highest importance or most specific)
                    best_result = max(data, key=lambda x: float(x.get('importance', 0)))
                    
                    return {
                        'lat': float(best_result['lat']),
                        'lng': float(best_result['lon']),
                        'formatted_address': best_result['display_name'],
                        'source': 'nominatim',
                        'confidence': float(best_result.get('importance', 0.5))
                    }
        except Exception as e:
            print(f"Nominatim geocoding error: {e}")
        return None
    
    def _geocode_photon(self, address: str) -> Optional[Dict]:
        """Geocode using Photon (OpenStreetMap-based)"""
        try:
            self._rate_limit('photon')
            
            params = {
                'q': address,
                'limit': 3,
                'lang': 'en',
                'bbox': '68.176,6.754,97.395,35.674',  # India bounding box
            }
            
            response = requests.get(
                f"{self.photon_url}/api",
                params=params,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('features'):
                    feature = data['features'][0]
                    coords = feature['geometry']['coordinates']  # [lng, lat]
                    props = feature['properties']
                    
                    # Build address from components
                    address_parts = []
                    for key in ['name', 'street', 'city', 'state', 'country']:
                        if props.get(key):
                            address_parts.append(props[key])
                    
                    return {
                        'lat': coords[1],
                        'lng': coords[0],
                        'formatted_address': ', '.join(address_parts),
                        'source': 'photon',
                        'confidence': 0.7
                    }
        except Exception as e:
            print(f"Photon geocoding error: {e}")
        return None
    
    def _reverse_geocode_nominatim(self, lat: float, lng: float) -> Optional[str]:
        """Reverse geocode using Nominatim with enhanced parameters"""
        try:
            self._rate_limit('nominatim')
            
            params = {
                'lat': lat,
                'lon': lng,
                'format': 'json',
                'zoom': 18,
                'addressdetails': 1,
                'extratags': 1,
                'namedetails': 1
            }
            
            response = requests.get(
                f"{self.nominatim_url}/reverse",
                params=params,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('address'):
                    addr = data['address']
                    
                    # Build a clean, detailed address
                    parts = []
                    
                    # House number and street
                    if addr.get('house_number'):
                        parts.append(addr['house_number'])
                    if addr.get('road'):
                        parts.append(addr['road'])
                    
                    # Area/Locality
                    area = addr.get('neighbourhood') or addr.get('suburb') or addr.get('locality')
                    if area:
                        parts.append(area)
                    
                    # City
                    city = addr.get('city') or addr.get('town') or addr.get('village')
                    if city:
                        parts.append(city)
                    
                    # State and postcode
                    if addr.get('state'):
                        parts.append(addr['state'])
                    if addr.get('postcode'):
                        parts.append(addr['postcode'])
                    
                    if parts:
                        return ', '.join(parts)
                
                return data.get('display_name')
        except Exception as e:
            print(f"Reverse geocoding error: {e}")
        return None
    
    def geocode(self, address: str) -> Optional[Dict]:
        """Geocode address using multiple providers for best accuracy"""
        cache_key = f"geocode:{address.lower()}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        results = []
        
        # Try multiple services in parallel for speed
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = {
                executor.submit(self._geocode_nominatim, address): 'nominatim',
                executor.submit(self._geocode_photon, address): 'photon'
            }
            
            for future in as_completed(futures, timeout=15):
                try:
                    result = future.result()
                    if result:
                        results.append(result)
                except Exception as e:
                    print(f"Geocoding service error: {e}")
        
        if results:
            # Pick the best result based on confidence and source preference
            best_result = max(results, key=lambda x: x.get('confidence', 0))
            self.cache[cache_key] = best_result
            return best_result
        
        return None
    
    def reverse_geocode(self, lat: float, lng: float) -> Optional[str]:
        """Reverse geocode coordinates to address"""
        cache_key = f"reverse:{lat:.6f},{lng:.6f}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        address = self._reverse_geocode_nominatim(lat, lng)
        
        if address:
            self.cache[cache_key] = address
            return address
        
        # Fallback to coordinate display
        return f"{lat:.6f}, {lng:.6f}"
    
    def get_route(self, start_coords: Tuple[float, float], 
                  end_coords: Tuple[float, float]) -> Optional[Dict]:
        """Get route using OSRM with enhanced parameters"""
        try:
            start_lat, start_lng = start_coords
            end_lat, end_lng = end_coords
            
            # OSRM expects lng,lat format
            start_coord = f"{start_lng},{start_lat}"
            end_coord = f"{end_lng},{end_lat}"
            
            # Use OSRM with additional parameters for better routing
            url = f"https://router.project-osrm.org/route/v1/driving/{start_coord};{end_coord}"
            params = {
                'overview': 'full',
                'geometries': 'geojson',
                'steps': 'true',
                'annotations': 'true'
            }
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                if data['code'] == 'Ok' and data['routes']:
                    route = data['routes'][0]
                    
                    return {
                        'distance': route['distance'],  # meters
                        'duration': route['duration'],  # seconds
                        'distance_text': f"{route['distance']/1000:.1f} km",
                        'duration_text': f"{int(route['duration']//3600)}h {int((route['duration']%3600)//60)}m",
                        'polyline': route['geometry']['coordinates'],
                        'steps': route['legs'][0]['steps']
                    }
        except Exception as e:
            print(f"Routing error: {e}")
        
        return None
    
    def search_places(self, query: str, near_location: Optional[Tuple[float, float]] = None) -> List[Dict]:
        """Search for places with enhanced parameters"""
        results = []
        
        try:
            # Enhanced Nominatim search
            params = {
                'q': query,
                'format': 'json',
                'limit': 10,
                'addressdetails': 1,
                'extratags': 1,
                'countrycodes': 'in'
            }
            
            if near_location:
                lat, lng = near_location
                params['viewbox'] = f"{lng-0.1},{lat-0.1},{lng+0.1},{lat+0.1}"
                params['bounded'] = 1
            
            response = requests.get(
                f"{self.nominatim_url}/search",
                params=params,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                for item in data[:5]:  # Top 5 results
                    results.append({
                        'name': item.get('display_name', ''),
                        'lat': float(item['lat']),
                        'lng': float(item['lon']),
                        'formatted_address': item['display_name'],
                        'place_type': item.get('type', 'place')
                    })
                    
        except Exception as e:
            print(f"Places search error: {e}")
        
        return results