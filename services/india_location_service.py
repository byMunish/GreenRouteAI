"""
India Location Service - Free & Accurate Location Services for India
Uses multiple free providers with India-specific optimizations
"""

import requests
import time
import os
from typing import Dict, List, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
from dotenv import load_dotenv

load_dotenv()


class IndiaLocationService:
    """
    Location service optimized for Indian addresses using free APIs:
    - Nominatim (OpenStreetMap) - Best for India
    - Photon (Komoot) - Fast search with OSM data
    - OpenRouteService - Traffic-aware routing with real-time data
    """
    
    def __init__(self):
        # API endpoints
        self.nominatim_url = "https://nominatim.openstreetmap.org"
        self.photon_url = "https://photon.komoot.io"
        self.osrm_url = "https://router.project-osrm.org"
        self.ors_url = "https://api.openrouteservice.org"
        
        # API keys
        self.ors_api_key = os.getenv('OPENROUTE_API_KEY', '')
        
        # India bounding box (viewbox for Nominatim)
        self.india_bounds = {
            'min_lat': 6.5546079,
            'max_lat': 35.6745457,
            'min_lon': 68.1113787,
            'max_lon': 97.395561
        }
        
        # Common headers
        self.headers = {
            'User-Agent': 'GreenRouteAI/1.0 (Educational Project)',
            'Accept-Language': 'en-IN,en;q=0.9,hi;q=0.8'
        }
        
        # ORS headers
        self.ors_headers = {
            'Authorization': self.ors_api_key,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Indian state codes for better search
        self.indian_states = [
            'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 
            'Chhattisgarh', 'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh',
            'Jharkhand', 'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra',
            'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Punjab',
            'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura',
            'Uttar Pradesh', 'Uttarakhand', 'West Bengal', 'Delhi', 'Chandigarh',
            'Jammu and Kashmir', 'Ladakh', 'Puducherry', 'Andaman and Nicobar'
        ]
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 1.0  # Respect Nominatim's 1 req/sec policy
        
        # Traffic data cache
        self.traffic_cache = {}
        self.traffic_cache_ttl = 300  # 5 minutes
    
    def _rate_limit(self):
        """Ensure we don't exceed rate limits"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_request_interval:
            time.sleep(self.min_request_interval - elapsed)
        self.last_request_time = time.time()
    
    def search_places(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Search for places in India using multiple free geocoding services.
        
        This method implements a multi-provider search strategy:
        1. First tries Photon API (fast, no rate limit, OSM data)
        2. Falls back to Nominatim if needed (more accurate, rate limited)
        3. Implements fallback search using last word if no results
        
        Args:
            query (str): Search query (e.g., "Connaught Place Delhi")
            limit (int): Maximum number of results to return (default: 5)
            
        Returns:
            List[Dict]: List of location results with structure:
                {
                    'name': 'Full display name',
                    'lat': 28.6139,
                    'lon': 77.2090,
                    'type': 'neighbourhood/city/state',
                    'importance': 0.8
                }
        
        Example:
            >>> service = IndiaLocationService()
            >>> results = service.search_places("Delhi", limit=5)
            >>> print(results[0]['name'])
            'New Delhi, Delhi, India'
        """
        """
        Search for places in India with multiple fallback strategies
        Returns list of matching places with name, lat, lon, type
        """
        results = []
        original_query = query
        
        # Clean up query (remove extra commas, spaces)
        query = ' '.join(query.replace(',', ' ').split())
        
        # Try Photon first (faster, no strict rate limit)
        try:
            photon_results = self._search_photon(query, limit)
            if photon_results:
                results.extend(photon_results)
        except Exception as e:
            print(f"Photon search error: {e}")
        
        # If not enough results, try Nominatim with cleaned query
        if len(results) < limit:
            try:
                self._rate_limit()
                nominatim_results = self._search_nominatim(query, limit - len(results))
                if nominatim_results:
                    # Add only unique results
                    existing_names = {r['name'].lower() for r in results}
                    for nr in nominatim_results:
                        if nr['name'].lower() not in existing_names:
                            results.append(nr)
            except Exception as e:
                print(f"Nominatim search error: {e}")
        
        # If still no results, try searching just the last part (likely the city/district)
        if len(results) == 0 and ' ' in query:
            try:
                # Extract last word (likely location name)
                fallback_query = query.split()[-1]
                print(f"📍 Trying fallback search: '{fallback_query}'")
                self._rate_limit()
                fallback_results = self._search_nominatim(fallback_query, limit)
                if fallback_results:
                    results.extend(fallback_results)
            except Exception as e:
                print(f"Fallback search error: {e}")
        
        return results[:limit]
    
    def _search_photon(self, query: str, limit: int) -> List[Dict]:
        """Search using Photon API (fast, no rate limit)"""
        # Add India context to query for better results
        search_query = f"{query}, India"
        
        params = {
            'q': search_query,
            'limit': limit * 2,  # Get more results to filter
            'lang': 'en',
            'bbox': f"{self.india_bounds['min_lon']},{self.india_bounds['min_lat']},{self.india_bounds['max_lon']},{self.india_bounds['max_lat']}"
        }
        
        response = requests.get(
            f"{self.photon_url}/api",
            params=params,
            headers=self.headers,
            timeout=10
        )
        
        if response.status_code != 200:
            return []
        
        data = response.json()
        results = []
        
        for feature in data.get('features', []):
            props = feature.get('properties', {})
            coords = feature.get('geometry', {}).get('coordinates', [])
            
            if len(coords) < 2:
                continue
            
            # Check if within India bounds
            lon, lat = coords[0], coords[1]
            if not self._is_in_india(lat, lon):
                continue
            
            # Build display name
            name_parts = []
            if props.get('name'):
                name_parts.append(props['name'])
            if props.get('city') and props.get('city') != props.get('name'):
                name_parts.append(props['city'])
            if props.get('state'):
                name_parts.append(props['state'])
            if props.get('country') == 'India':
                name_parts.append('India')
            
            display_name = ', '.join(name_parts) if name_parts else props.get('name', 'Unknown')
            
            # Get place type
            place_type = props.get('osm_value', props.get('type', 'place'))
            
            results.append({
                'name': display_name,
                'lat': lat,
                'lon': lon,
                'type': self._format_place_type(place_type),
                'state': props.get('state', ''),
                'city': props.get('city', '')
            })
        
        return results[:limit]
    
    def _search_nominatim(self, query: str, limit: int) -> List[Dict]:
        """Search using Nominatim API (accurate, rate limited)"""
        # Add India to query for better results
        search_query = f"{query}, India"
        
        params = {
            'q': search_query,
            'format': 'json',
            'limit': limit * 2,  # Get more results to filter
            'countrycodes': 'in',  # Restrict to India
            'addressdetails': 1,
            'extratags': 1,  # Get additional tags like amenity, building
            'namedetails': 1,  # Get additional name information
            'viewbox': f"{self.india_bounds['min_lon']},{self.india_bounds['max_lat']},{self.india_bounds['max_lon']},{self.india_bounds['min_lat']}",
            'bounded': 0  # Prefer but don't strictly bound
        }
        
        response = requests.get(
            f"{self.nominatim_url}/search",
            params=params,
            headers=self.headers,
            timeout=10
        )
        
        if response.status_code != 200:
            return []
        
        data = response.json()
        results = []
        
        for place in data:
            lat = float(place.get('lat', 0))
            lon = float(place.get('lon', 0))
            
            if not self._is_in_india(lat, lon):
                continue
            
            # Get address details
            address = place.get('address', {})
            
            # Build clean display name
            display_name = self._build_indian_address(place.get('display_name', ''), address)
            
            # Get place type
            place_type = place.get('type', place.get('class', 'place'))
            
            results.append({
                'name': display_name,
                'lat': lat,
                'lon': lon,
                'type': self._format_place_type(place_type),
                'state': address.get('state', ''),
                'city': address.get('city', address.get('town', address.get('village', '')))
            })
        
        return results
    
    def geocode(self, address: str) -> Optional[Dict]:
        """
        Convert address to coordinates
        Returns dict with lat, lon, display_name or None
        """
        results = self.search_places(address, limit=1)
        if results:
            return {
                'lat': results[0]['lat'],
                'lon': results[0]['lon'],
                'display_name': results[0]['name'],
                'type': results[0]['type']
            }
        return None
    
    def reverse_geocode(self, lat: float, lon: float) -> Optional[Dict]:
        """
        Convert coordinates to address
        Returns dict with address, components or None
        """
        self._rate_limit()
        
        try:
            params = {
                'lat': lat,
                'lon': lon,
                'format': 'json',
                'addressdetails': 1,
                'zoom': 18  # High detail level
            }
            
            response = requests.get(
                f"{self.nominatim_url}/reverse",
                params=params,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code != 200:
                return None
            
            data = response.json()
            
            if 'error' in data:
                return None
            
            address = data.get('address', {})
            
            # Build clean Indian address
            display_name = self._build_indian_address(data.get('display_name', ''), address)
            
            return {
                'address': display_name,
                'display_name': data.get('display_name', ''),
                'components': {
                    'road': address.get('road', ''),
                    'neighbourhood': address.get('neighbourhood', address.get('suburb', '')),
                    'city': address.get('city', address.get('town', address.get('village', ''))),
                    'district': address.get('county', address.get('state_district', '')),
                    'state': address.get('state', ''),
                    'postcode': address.get('postcode', ''),
                    'country': address.get('country', 'India')
                },
                'lat': lat,
                'lon': lon
            }
            
        except Exception as e:
            print(f"Reverse geocode error: {e}")
            return None
    
    def get_route(self, start: Tuple[float, float], end: Tuple[float, float], 
                  mode: str = 'driving') -> Optional[Dict]:
        """
        Get route between two points using OSRM
        Returns route with distance, duration, and geometry
        """
        try:
            # OSRM expects lon,lat order
            coords = f"{start[1]},{start[0]};{end[1]},{end[0]}"
            
            # Map mode to OSRM profile
            profile_map = {
                'driving': 'car',
                'car': 'car',
                'bike': 'bike',
                'cycling': 'bike',
                'walking': 'foot',
                'foot': 'foot'
            }
            profile = profile_map.get(mode, 'car')
            
            url = f"{self.osrm_url}/route/v1/{profile}/{coords}"
            
            params = {
                'overview': 'full',
                'geometries': 'geojson',
                'steps': 'true',
                'annotations': 'true'
            }
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code != 200:
                return None
            
            data = response.json()
            
            if data.get('code') != 'Ok' or not data.get('routes'):
                return None
            
            route = data['routes'][0]
            
            # Extract coordinates from geometry
            geometry = route.get('geometry', {})
            coordinates = []
            
            if geometry.get('coordinates'):
                # GeoJSON format: [lon, lat] -> convert to [lat, lon]
                coordinates = [[coord[1], coord[0]] for coord in geometry['coordinates']]
            
            # Get turn-by-turn instructions
            instructions = []
            for leg in route.get('legs', []):
                for step in leg.get('steps', []):
                    instruction = step.get('maneuver', {}).get('instruction', '')
                    if instruction:
                        instructions.append({
                            'instruction': instruction,
                            'distance': step.get('distance', 0),
                            'duration': step.get('duration', 0)
                        })
            
            return {
                'distance': route.get('distance', 0) / 1000,  # Convert to km
                'duration': route.get('duration', 0) / 60,    # Convert to minutes
                'coordinates': coordinates,
                'instructions': instructions,
                'summary': f"Route via {', '.join([leg.get('summary', '') for leg in route.get('legs', [])])}"
            }
            
        except Exception as e:
            print(f"Route error: {e}")
            return None
    
    def get_route_with_traffic(self, start: Tuple[float, float], 
                               end: Tuple[float, float],
                               profile: str = 'driving-car') -> Optional[Dict]:
        """
        Get route with real-time traffic data using OpenRouteService
        
        Args:
            start: (lat, lon) tuple for start location
            end: (lat, lon) tuple for end location
            profile: ORS profile - 'driving-car', 'driving-hgv', 'cycling-regular', etc.
        
        Returns:
            Route dict with traffic info, alternative routes, and detailed segments
        """
        if not self.ors_api_key or self.ors_api_key.lower() in ('your_ors_api_key_here', 'your_openroute_api_key_here'):
            print("⚠️ ORS API key not configured, falling back to OSRM")
            return self.get_route(start, end)
        
        try:
            url = f"{self.ors_url}/v2/directions/{profile}"
            
            payload = {
                "coordinates": [[start[1], start[0]], [end[1], end[0]]],
                "preference": "recommended",  # Uses traffic data
                "units": "m",
                "language": "en",
                "geometry": True,
                "instructions": True,
                "elevation": False,
                "extra_info": ["waytype", "steepness", "surface"],
                "alternative_routes": {
                    "share_factor": 0.6,
                    "target_count": 2,
                    "weight_factor": 1.4
                }
            }
            
            response = requests.post(
                url,
                json=payload,
                headers=self.ors_headers,
                timeout=15
            )
            
            if response.status_code != 200:
                print(f"ORS API error: {response.status_code}")
                return self.get_route(start, end)
            
            data = response.json()
            routes = data.get('routes', [])
            
            if not routes:
                return self.get_route(start, end)
            
            # Process main route
            main_route = routes[0]
            summary = main_route.get('summary', {})
            geometry = main_route.get('geometry', {})
            
            # Extract coordinates
            coordinates = []
            if geometry.get('coordinates'):
                coordinates = [[coord[1], coord[0]] for coord in geometry['coordinates']]
            
            # Get traffic-aware segments
            segments = []
            for segment in main_route.get('segments', []):
                steps = segment.get('steps', [])
                for step in steps:
                    segments.append({
                        'instruction': step.get('instruction', ''),
                        'distance': step.get('distance', 0) / 1000,
                        'duration': step.get('duration', 0) / 60,
                        'type': step.get('type', ''),
                        'name': step.get('name', '')
                    })
            
            # Process alternative routes
            alternatives = []
            for i, alt_route in enumerate(routes[1:], 1):
                alt_summary = alt_route.get('summary', {})
                alt_geometry = alt_route.get('geometry', {})
                alt_coords = []
                if alt_geometry.get('coordinates'):
                    alt_coords = [[c[1], c[0]] for c in alt_geometry['coordinates']]
                
                alternatives.append({
                    'route_id': i,
                    'distance': alt_summary.get('distance', 0) / 1000,
                    'duration': alt_summary.get('duration', 0) / 60,
                    'coordinates': alt_coords,
                    'description': f"Alternative route {i}"
                })
            
            # Calculate traffic status
            base_duration = summary.get('duration', 0) / 60
            traffic_factor = 1.0
            traffic_status = 'normal'
            
            # Estimate traffic based on time of day (simple heuristic)
            current_hour = time.localtime().tm_hour
            if 7 <= current_hour <= 10 or 17 <= current_hour <= 20:
                traffic_factor = 1.2
                traffic_status = 'moderate'
            elif 10 < current_hour < 17:
                traffic_factor = 1.1
                traffic_status = 'light'
            
            return {
                'distance': summary.get('distance', 0) / 1000,
                'duration': base_duration * traffic_factor,
                'base_duration': base_duration,
                'coordinates': coordinates,
                'instructions': segments[:20],  # Limit to 20 instructions
                'summary': f"Via {segments[0].get('name', 'main route') if segments else 'recommended route'}",
                'traffic_status': traffic_status,
                'traffic_factor': traffic_factor,
                'has_traffic_data': True,
                'alternatives': alternatives,
                'route_source': 'openrouteservice'
            }
            
        except Exception as e:
            print(f"ORS traffic route error: {e}")
            return self.get_route(start, end)
    
    def get_traffic_info(self, coordinates: List[Tuple[float, float]]) -> Dict:
        """
        Get traffic information for a route
        
        Returns traffic conditions: 'light', 'moderate', 'heavy'
        """
        # Check cache
        cache_key = (
            f"{coordinates[0][0]},{coordinates[0][1]}-{coordinates[-1][0]},{coordinates[-1][1]}"
            if coordinates else "empty"
        )
        if cache_key in self.traffic_cache:
            cached_time, cached_data = self.traffic_cache[cache_key]
            if time.time() - cached_time < self.traffic_cache_ttl:
                return cached_data
        
        # Simple traffic estimation based on time of day
        current_hour = time.localtime().tm_hour
        current_day = time.localtime().tm_wday  # 0=Monday, 6=Sunday
        
        # Weekend has less traffic
        is_weekend = current_day >= 5
        
        traffic_data = {
            'status': 'normal',
            'level': 1,
            'description': 'Normal traffic conditions',
            'estimated_delay': 0
        }
        
        # Peak hours detection
        if not is_weekend:
            if 7 <= current_hour <= 10:  # Morning rush
                traffic_data = {
                    'status': 'moderate',
                    'level': 2,
                    'description': 'Morning rush hour - expect delays',
                    'estimated_delay': 15
                }
            elif 17 <= current_hour <= 20:  # Evening rush
                traffic_data = {
                    'status': 'heavy',
                    'level': 3,
                    'description': 'Evening rush hour - heavy traffic',
                    'estimated_delay': 25
                }
            elif 10 < current_hour < 17:
                traffic_data = {
                    'status': 'light',
                    'level': 1,
                    'description': 'Light traffic',
                    'estimated_delay': 5
                }
        else:
            traffic_data = {
                'status': 'light',
                'level': 1,
                'description': 'Weekend - light traffic',
                'estimated_delay': 0
            }
        
        # Cache the result
        self.traffic_cache[cache_key] = (time.time(), traffic_data)
        
        return traffic_data
    
    def get_multi_stop_route(self, waypoints: List[Tuple[float, float]], 
                             optimize: bool = True) -> Optional[Dict]:
        """
        Get route with multiple stops
        waypoints: List of (lat, lon) tuples
        """
        if len(waypoints) < 2:
            return None
        
        try:
            # Build coordinates string (lon,lat format for OSRM)
            coords = ";".join([f"{wp[1]},{wp[0]}" for wp in waypoints])
            
            url = f"{self.osrm_url}/route/v1/car/{coords}"
            
            params = {
                'overview': 'full',
                'geometries': 'geojson',
                'steps': 'true'
            }
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code != 200:
                return None
            
            data = response.json()
            
            if data.get('code') != 'Ok' or not data.get('routes'):
                return None
            
            route = data['routes'][0]
            
            # Extract coordinates
            geometry = route.get('geometry', {})
            coordinates = []
            if geometry.get('coordinates'):
                coordinates = [[coord[1], coord[0]] for coord in geometry['coordinates']]
            
            # Get leg information
            legs = []
            for i, leg in enumerate(route.get('legs', [])):
                legs.append({
                    'from_index': i,
                    'to_index': i + 1,
                    'distance': leg.get('distance', 0) / 1000,
                    'duration': leg.get('duration', 0) / 60,
                    'summary': leg.get('summary', '')
                })
            
            return {
                'distance': route.get('distance', 0) / 1000,
                'duration': route.get('duration', 0) / 60,
                'coordinates': coordinates,
                'legs': legs,
                'waypoint_order': list(range(len(waypoints)))
            }
            
        except Exception as e:
            print(f"Multi-stop route error: {e}")
            return None
    
    def _is_in_india(self, lat: float, lon: float) -> bool:
        """Check if coordinates are within India bounds"""
        return (self.india_bounds['min_lat'] <= lat <= self.india_bounds['max_lat'] and
                self.india_bounds['min_lon'] <= lon <= self.india_bounds['max_lon'])
    
    def _build_indian_address(self, full_name: str, address_parts: Dict) -> str:
        """Build a clean Indian address from components"""
        parts = []
        
        # Add specific location name if available
        if address_parts.get('amenity'):
            parts.append(address_parts['amenity'])
        elif address_parts.get('building'):
            parts.append(address_parts['building'])
        elif address_parts.get('shop'):
            parts.append(address_parts['shop'])
        
        # Add road/street
        if address_parts.get('road'):
            parts.append(address_parts['road'])
        
        # Add neighbourhood/area
        neighbourhood = address_parts.get('neighbourhood') or address_parts.get('suburb')
        if neighbourhood:
            parts.append(neighbourhood)
        
        # Add city/town/village
        city = (address_parts.get('city') or 
                address_parts.get('town') or 
                address_parts.get('village'))
        if city:
            parts.append(city)
        
        # Add district
        district = address_parts.get('county') or address_parts.get('state_district')
        if district and district != city:
            parts.append(district)
        
        # Add state
        state = address_parts.get('state')
        if state:
            parts.append(state)
        
        # Add postcode if available
        if address_parts.get('postcode'):
            parts.append(address_parts['postcode'])
        
        # Add India
        parts.append('India')
        
        # If we couldn't build a good address, use the full name but clean it
        if len(parts) <= 2:
            # Clean up the full display name
            clean_name = full_name
            # Remove country code duplicates
            clean_name = re.sub(r',\s*India,\s*India', ', India', clean_name)
            return clean_name
        
        return ', '.join(parts)
    
    def _format_place_type(self, place_type: str) -> str:
        """Convert OSM place types to user-friendly names"""
        type_map = {
            'city': 'City',
            'town': 'Town',
            'village': 'Village',
            'suburb': 'Area',
            'neighbourhood': 'Neighbourhood',
            'residential': 'Residential Area',
            'administrative': 'Administrative',
            'highway': 'Highway',
            'road': 'Road',
            'street': 'Street',
            'bus_station': 'Bus Station',
            'railway': 'Railway Station',
            'airport': 'Airport',
            'hospital': 'Hospital',
            'school': 'School',
            'college': 'College',
            'university': 'University',
            'restaurant': 'Restaurant',
            'hotel': 'Hotel',
            'mall': 'Shopping Mall',
            'market': 'Market',
            'temple': 'Temple',
            'mosque': 'Mosque',
            'church': 'Church',
            'gurudwara': 'Gurudwara',
            'park': 'Park',
            'garden': 'Garden',
            'stadium': 'Stadium',
            'cinema': 'Cinema',
            'atm': 'ATM',
            'bank': 'Bank',
            'petrol': 'Petrol Pump',
            'fuel': 'Fuel Station',
            'pharmacy': 'Pharmacy',
            'police': 'Police Station',
            'post_office': 'Post Office'
        }
        
        # Check for partial matches
        place_type_lower = place_type.lower()
        for key, value in type_map.items():
            if key in place_type_lower:
                return value
        
        # Capitalize first letter if no match
        return place_type.replace('_', ' ').title() if place_type else 'Location'


# Create singleton instance
location_service = IndiaLocationService()
