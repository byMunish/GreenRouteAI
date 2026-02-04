"""
Green Route AI - Route Optimizer
Combines multiple algorithms and factors for optimal route selection.
"""
from typing import Dict, List, Optional, Tuple
from .dijkstra import DijkstraRouter
from .astar import AStarRouter
import math


class RouteOptimizer:
    """
    Advanced Route Optimizer that combines multiple algorithms
    and optimization strategies for delivery route planning.
    
    Features:
    - Multi-algorithm comparison (Dijkstra vs A*)
    - Multi-stop route optimization (TSP-like)
    - Fuel efficiency optimization
    - Time-based optimization
    - CO2 emission minimization
    """
    
    def __init__(self):
        self.dijkstra = DijkstraRouter()
        self.astar = AStarRouter()
        
        # Default settings
        self.default_speed = 40  # km/h
        self.default_mileage = 15  # km/l
        self.fuel_price = 100  # INR/liter
    
    def configure(self, speed: float = None, mileage: float = None, fuel_price: float = None):
        """Configure optimizer settings"""
        if speed:
            self.default_speed = speed
        if mileage:
            self.default_mileage = mileage
        if fuel_price:
            self.fuel_price = fuel_price
    
    def load_network(self, nodes: List[Dict], edges: List[Dict] = None):
        """Load road network into both algorithms"""
        self.dijkstra.build_graph_from_coordinates(nodes, edges)
        self.astar.build_graph_from_coordinates(nodes, edges)
    
    def optimize_single_route(self, start: str, end: str, 
                              preferences: Dict = None) -> Dict:
        """
        Find the optimal route between two points
        
        preferences:
        - priority: 'shortest', 'fastest', 'eco', 'balanced'
        - avoid_highways: bool
        - max_distance: float
        - vehicle_type: 'bike', 'car', 'van', 'truck'
        """
        preferences = preferences or {}
        priority = preferences.get('priority', 'balanced')
        
        # Get routes from both algorithms
        dijkstra_result = self.dijkstra.find_shortest_path(start, end)
        astar_result = self.astar.find_optimal_path(start, end, optimization_mode=priority)
        
        # Compare and select best
        routes = []
        
        if dijkstra_result:
            dijkstra_result['score'] = self._calculate_route_score(dijkstra_result, preferences)
            routes.append(dijkstra_result)
        
        if astar_result:
            astar_result['score'] = self._calculate_route_score(astar_result, preferences)
            routes.append(astar_result)
        
        if not routes:
            return None
        
        # Select route with best score
        best_route = max(routes, key=lambda x: x['score'])
        
        # Add detailed metrics
        best_route['metrics'] = self._calculate_metrics(best_route, preferences)
        
        return best_route
    
    def optimize_multi_stop(self, origin: str, destinations: List[str], 
                            return_to_origin: bool = False) -> Dict:
        """
        Optimize route for multiple delivery stops (TSP approximation)
        Uses nearest neighbor heuristic for efficiency
        
        Args:
            origin: Starting point
            destinations: List of delivery locations
            return_to_origin: Whether to return to start
        
        Returns:
            Optimized route with total distance and time
        """
        if not destinations:
            return None
        
        unvisited = set(destinations)
        current = origin
        route = [origin]
        total_distance = 0
        segments = []
        
        while unvisited:
            # Find nearest unvisited destination
            nearest = None
            min_distance = float('infinity')
            nearest_segment = None
            
            for dest in unvisited:
                result = self.dijkstra.find_shortest_path(current, dest)
                if result and result['distance'] < min_distance:
                    min_distance = result['distance']
                    nearest = dest
                    nearest_segment = result
            
            if nearest is None:
                break
            
            route.append(nearest)
            total_distance += min_distance
            segments.append(nearest_segment)
            unvisited.remove(nearest)
            current = nearest
        
        # Return to origin if requested
        if return_to_origin and route[-1] != origin:
            result = self.dijkstra.find_shortest_path(current, origin)
            if result:
                route.append(origin)
                total_distance += result['distance']
                segments.append(result)
        
        # Combine all path coordinates
        all_coordinates = []
        for segment in segments:
            if 'path_coordinates' in segment:
                all_coordinates.extend(segment['path_coordinates'])
        
        return {
            'route': route,
            'total_distance': total_distance,
            'segments': segments,
            'path_coordinates': all_coordinates,
            'stop_count': len(destinations),
            'metrics': self._calculate_metrics({'distance': total_distance}, {})
        }
    
    def compare_routes(self, start: str, end: str) -> List[Dict]:
        """
        Generate and compare multiple route options
        """
        routes = []
        
        # Dijkstra route
        dijkstra_result = self.dijkstra.find_shortest_path(start, end)
        if dijkstra_result:
            dijkstra_result['route_type'] = 'Shortest Path (Dijkstra)'
            dijkstra_result['metrics'] = self._calculate_metrics(dijkstra_result, {})
            routes.append(dijkstra_result)
        
        # A* routes with different modes
        for mode in ['shortest', 'fastest', 'eco']:
            astar_result = self.astar.find_optimal_path(start, end, optimization_mode=mode)
            if astar_result:
                # Check if this path is different from existing
                is_unique = True
                for existing in routes:
                    if existing.get('path') == astar_result.get('path'):
                        is_unique = False
                        break
                
                if is_unique:
                    mode_names = {
                        'shortest': 'Shortest Distance (A*)',
                        'fastest': 'Fastest Route (A*)',
                        'eco': 'Eco-Friendly (A*)'
                    }
                    astar_result['route_type'] = mode_names[mode]
                    astar_result['metrics'] = self._calculate_metrics(astar_result, {'priority': mode})
                    routes.append(astar_result)
        
        # Sort by efficiency score
        routes.sort(key=lambda x: x.get('metrics', {}).get('efficiency_score', 0), reverse=True)
        
        return routes
    
    def _calculate_route_score(self, route: Dict, preferences: Dict) -> float:
        """Calculate a score for route comparison"""
        distance = route.get('distance', float('infinity'))
        efficiency = route.get('efficiency_score', 0.5)
        
        priority = preferences.get('priority', 'balanced')
        
        # Lower distance is better, higher efficiency is better
        base_score = (1000 / max(distance, 1)) * efficiency
        
        # Apply priority multipliers
        if priority == 'shortest':
            base_score *= (100 / max(distance, 1))
        elif priority == 'fastest':
            base_score *= efficiency * 2
        elif priority == 'eco':
            base_score *= efficiency * 1.5
        
        return base_score
    
    def _calculate_metrics(self, route: Dict, preferences: Dict) -> Dict:
        """Calculate detailed metrics for a route"""
        distance = route.get('distance', 0)
        
        # Time calculation
        speed = preferences.get('speed', self.default_speed)
        time_hours = distance / speed if speed > 0 else 0
        time_minutes = time_hours * 60
        
        # Fuel calculation
        mileage = preferences.get('mileage', self.default_mileage)
        fuel_liters = distance / mileage if mileage > 0 else 0
        
        # Cost calculation
        fuel_price = preferences.get('fuel_price', self.fuel_price)
        fuel_cost = fuel_liters * fuel_price
        
        # CO2 emissions (kg)
        co2_per_liter = 2.31  # Average for petrol
        co2_emissions = fuel_liters * co2_per_liter
        
        # Efficiency score (0-100)
        efficiency_score = route.get('efficiency_score', 0.7) * 100
        
        return {
            'distance_km': round(distance, 2),
            'time_minutes': round(time_minutes, 1),
            'time_formatted': self._format_time(time_minutes),
            'fuel_liters': round(fuel_liters, 2),
            'fuel_cost_inr': round(fuel_cost, 2),
            'co2_emissions_kg': round(co2_emissions, 2),
            'efficiency_score': round(efficiency_score, 1),
            'speed_kmh': speed,
            'mileage_kmpl': mileage
        }
    
    def _format_time(self, minutes: float) -> str:
        """Format minutes into readable time string"""
        if minutes < 60:
            return f"{int(minutes)} min"
        else:
            hours = int(minutes // 60)
            mins = int(minutes % 60)
            return f"{hours}h {mins}m"
    
    def haversine_distance(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        """Calculate straight-line distance between coordinates (km)"""
        lat1, lon1 = math.radians(coord1[0]), math.radians(coord1[1])
        lat2, lon2 = math.radians(coord2[0]), math.radians(coord2[1])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return c * 6371


# Example usage
if __name__ == "__main__":
    optimizer = RouteOptimizer()
    
    # Sample network
    nodes = [
        {'id': 'Warehouse', 'lat': 28.5355, 'lon': 77.3910},
        {'id': 'Customer1', 'lat': 28.6139, 'lon': 77.2090},
        {'id': 'Customer2', 'lat': 28.4595, 'lon': 77.0266},
        {'id': 'Customer3', 'lat': 28.4089, 'lon': 77.3178},
    ]
    
    edges = [
        {'from': 'Warehouse', 'to': 'Customer1', 'weight': 20},
        {'from': 'Warehouse', 'to': 'Customer3', 'weight': 15},
        {'from': 'Customer1', 'to': 'Customer2', 'weight': 30},
        {'from': 'Customer2', 'to': 'Customer3', 'weight': 35},
        {'from': 'Customer3', 'to': 'Customer1', 'weight': 25},
    ]
    
    optimizer.load_network(nodes, edges)
    optimizer.configure(speed=40, mileage=15, fuel_price=100)
    
    # Optimize multi-stop delivery
    result = optimizer.optimize_multi_stop(
        'Warehouse', 
        ['Customer1', 'Customer2', 'Customer3'],
        return_to_origin=True
    )
    
    if result:
        print(f"Optimized Route: {' → '.join(result['route'])}")
        print(f"Total Distance: {result['total_distance']:.2f} km")
        print(f"Metrics: {result['metrics']}")
