"""
Green Route AI - A* Algorithm Implementation
Advanced pathfinding algorithm that uses heuristics for faster search.
"""
import heapq
from typing import Dict, List, Tuple, Optional, Callable
import math


class AStarRouter:
    """
    Implementation of A* (A-Star) Search Algorithm
    
    A* is an informed search algorithm that uses heuristics to guide the search,
    making it more efficient than Dijkstra's algorithm for single-target searches.
    
    f(n) = g(n) + h(n)
    - g(n): Cost from start to current node
    - h(n): Estimated cost from current node to goal (heuristic)
    
    Time Complexity: O(E) in best case, O(V²) in worst case
    Space Complexity: O(V)
    """
    
    def __init__(self):
        self.graph: Dict[str, List[Tuple[str, float, Dict]]] = {}  # node -> [(neighbor, weight, metadata)]
        self.coordinates: Dict[str, Tuple[float, float]] = {}
        self.traffic_factors: Dict[Tuple[str, str], float] = {}  # Edge traffic multipliers
    
    def add_node(self, node_id: str, lat: float, lon: float):
        """Add a node with coordinates to the graph"""
        if node_id not in self.graph:
            self.graph[node_id] = []
        self.coordinates[node_id] = (lat, lon)
    
    def add_edge(self, from_node: str, to_node: str, weight: float, 
                 metadata: Dict = None, bidirectional: bool = True):
        """
        Add a weighted edge with optional metadata
        
        metadata can include:
        - road_type: 'highway', 'main_road', 'local'
        - traffic_level: 0.0 to 1.0 (congestion factor)
        - road_condition: 'good', 'average', 'poor'
        """
        if from_node not in self.graph:
            self.graph[from_node] = []
        if to_node not in self.graph:
            self.graph[to_node] = []
        
        metadata = metadata or {}
        
        self.graph[from_node].append((to_node, weight, metadata))
        
        if bidirectional:
            self.graph[to_node].append((from_node, weight, metadata))
    
    def set_traffic(self, from_node: str, to_node: str, factor: float):
        """
        Set traffic factor for an edge
        factor: 1.0 = normal, 1.5 = moderate traffic, 2.0 = heavy traffic
        """
        self.traffic_factors[(from_node, to_node)] = factor
        self.traffic_factors[(to_node, from_node)] = factor
    
    def haversine_distance(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        """
        Calculate the great-circle distance between two points (km)
        Used as the heuristic function
        """
        lat1, lon1 = math.radians(coord1[0]), math.radians(coord1[1])
        lat2, lon2 = math.radians(coord2[0]), math.radians(coord2[1])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return c * 6371  # Earth's radius in km
    
    def manhattan_heuristic(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        """Manhattan distance heuristic (useful for grid-like road networks)"""
        # Approximate km per degree
        km_per_lat = 111
        km_per_lon = 111 * math.cos(math.radians(coord1[0]))
        
        lat_diff = abs(coord2[0] - coord1[0]) * km_per_lat
        lon_diff = abs(coord2[1] - coord1[1]) * km_per_lon
        
        return lat_diff + lon_diff
    
    def get_edge_cost(self, from_node: str, to_node: str, base_weight: float, 
                      metadata: Dict, optimization_mode: str = 'balanced') -> float:
        """
        Calculate actual edge cost considering various factors
        
        optimization_mode:
        - 'shortest': Pure distance
        - 'fastest': Consider traffic
        - 'eco': Optimize for fuel efficiency
        - 'balanced': Mix of all factors
        """
        cost = base_weight
        
        # Apply traffic factor
        traffic = self.traffic_factors.get((from_node, to_node), 1.0)
        
        # Road condition multiplier
        road_condition_multipliers = {
            'good': 1.0,
            'average': 1.1,
            'poor': 1.3
        }
        condition = metadata.get('road_condition', 'average')
        condition_mult = road_condition_multipliers.get(condition, 1.0)
        
        # Road type preference (for eco mode)
        road_type_multipliers = {
            'highway': 0.8,  # More efficient
            'main_road': 1.0,
            'local': 1.2  # Less efficient due to stops
        }
        road_type = metadata.get('road_type', 'main_road')
        road_mult = road_type_multipliers.get(road_type, 1.0)
        
        if optimization_mode == 'shortest':
            return cost
        elif optimization_mode == 'fastest':
            return cost * traffic
        elif optimization_mode == 'eco':
            return cost * condition_mult * road_mult
        else:  # balanced
            return cost * (0.5 + 0.2 * traffic + 0.15 * condition_mult + 0.15 * road_mult)
    
    def find_optimal_path(self, start: str, end: str, 
                          optimization_mode: str = 'balanced',
                          heuristic: str = 'haversine') -> Optional[Dict]:
        """
        Find the optimal path from start to end using A* algorithm
        
        Args:
            start: Starting node ID
            end: Destination node ID
            optimization_mode: 'shortest', 'fastest', 'eco', or 'balanced'
            heuristic: 'haversine' or 'manhattan'
        
        Returns:
            {
                'path': ['A', 'B', 'C'],
                'distance': 15.5,
                'estimated_time': 25,
                'visited_nodes': 8,
                'efficiency_score': 0.85,
                'steps': [...]
            }
        """
        if start not in self.graph or end not in self.graph:
            return None
        
        if start not in self.coordinates or end not in self.coordinates:
            return None
        
        # Select heuristic function
        heuristic_func = self.haversine_distance if heuristic == 'haversine' else self.manhattan_heuristic
        
        # Priority queue: (f_score, g_score, node, path)
        # f_score = g_score + h_score
        start_h = heuristic_func(self.coordinates[start], self.coordinates[end])
        pq = [(start_h, 0, start, [start])]
        
        # Best g_score for each node
        g_scores = {node: float('infinity') for node in self.graph}
        g_scores[start] = 0
        
        # Visited nodes
        visited = set()
        
        # Steps for visualization
        steps = []
        
        while pq:
            f_score, g_score, current, path = heapq.heappop(pq)
            
            if current in visited:
                continue
            
            visited.add(current)
            
            # Record step
            steps.append({
                'node': current,
                'g_score': g_score,
                'f_score': f_score,
                'coordinates': self.coordinates.get(current)
            })
            
            # Found destination
            if current == end:
                # Calculate path coordinates
                path_coordinates = [
                    self.coordinates[node] for node in path
                    if node in self.coordinates
                ]
                
                # Calculate actual distance
                actual_distance = self._calculate_path_distance(path)
                
                # Calculate efficiency score (actual vs straight-line)
                straight_line = heuristic_func(
                    self.coordinates[start], 
                    self.coordinates[end]
                )
                efficiency = straight_line / actual_distance if actual_distance > 0 else 1.0
                
                return {
                    'path': path,
                    'path_coordinates': path_coordinates,
                    'distance': actual_distance,
                    'g_score': g_score,
                    'visited_nodes': len(visited),
                    'efficiency_score': min(efficiency, 1.0),
                    'optimization_mode': optimization_mode,
                    'steps': steps,
                    'algorithm': 'astar'
                }
            
            # Explore neighbors
            for neighbor, weight, metadata in self.graph[current]:
                if neighbor in visited:
                    continue
                
                # Calculate edge cost based on optimization mode
                edge_cost = self.get_edge_cost(current, neighbor, weight, metadata, optimization_mode)
                new_g_score = g_score + edge_cost
                
                if new_g_score < g_scores[neighbor]:
                    g_scores[neighbor] = new_g_score
                    
                    # Calculate heuristic
                    h_score = heuristic_func(
                        self.coordinates[neighbor],
                        self.coordinates[end]
                    )
                    
                    new_f_score = new_g_score + h_score
                    new_path = path + [neighbor]
                    
                    heapq.heappush(pq, (new_f_score, new_g_score, neighbor, new_path))
        
        return None  # No path found
    
    def _calculate_path_distance(self, path: List[str]) -> float:
        """Calculate total distance of a path"""
        total = 0
        for i in range(len(path) - 1):
            for neighbor, weight, _ in self.graph[path[i]]:
                if neighbor == path[i + 1]:
                    total += weight
                    break
        return total
    
    def find_multiple_routes(self, start: str, end: str, count: int = 3) -> List[Dict]:
        """
        Find multiple alternative routes for comparison
        """
        routes = []
        
        # Different optimization modes give different routes
        modes = ['shortest', 'fastest', 'eco', 'balanced']
        
        seen_paths = set()
        
        for mode in modes:
            if len(routes) >= count:
                break
            
            result = self.find_optimal_path(start, end, optimization_mode=mode)
            
            if result:
                path_key = tuple(result['path'])
                if path_key not in seen_paths:
                    seen_paths.add(path_key)
                    routes.append(result)
        
        return routes[:count]
    
    def build_graph_from_coordinates(self, nodes: List[Dict], edges: List[Dict] = None):
        """Build graph from coordinate data"""
        for node in nodes:
            self.add_node(node['id'], node['lat'], node['lon'])
        
        if edges:
            for edge in edges:
                metadata = {
                    'road_type': edge.get('road_type', 'main_road'),
                    'road_condition': edge.get('road_condition', 'average'),
                    'traffic_level': edge.get('traffic_level', 0.5)
                }
                self.add_edge(edge['from'], edge['to'], edge['weight'], metadata)
        else:
            # Auto-connect based on distance
            node_ids = list(self.coordinates.keys())
            for i, node1 in enumerate(node_ids):
                for node2 in node_ids[i+1:]:
                    dist = self.haversine_distance(
                        self.coordinates[node1],
                        self.coordinates[node2]
                    )
                    if dist <= 50:  # 50km threshold
                        self.add_edge(node1, node2, dist)


# Example usage
if __name__ == "__main__":
    router = AStarRouter()
    
    # Delhi NCR network
    nodes = [
        {'id': 'Noida', 'lat': 28.5355, 'lon': 77.3910},
        {'id': 'Delhi', 'lat': 28.6139, 'lon': 77.2090},
        {'id': 'Gurgaon', 'lat': 28.4595, 'lon': 77.0266},
        {'id': 'Faridabad', 'lat': 28.4089, 'lon': 77.3178},
        {'id': 'Ghaziabad', 'lat': 28.6692, 'lon': 77.4538},
    ]
    
    edges = [
        {'from': 'Noida', 'to': 'Delhi', 'weight': 20, 'road_type': 'highway'},
        {'from': 'Noida', 'to': 'Ghaziabad', 'weight': 15, 'road_type': 'main_road'},
        {'from': 'Delhi', 'to': 'Gurgaon', 'weight': 30, 'road_type': 'highway'},
        {'from': 'Delhi', 'to': 'Ghaziabad', 'weight': 25, 'road_type': 'main_road'},
        {'from': 'Gurgaon', 'to': 'Faridabad', 'weight': 35, 'road_type': 'local'},
        {'from': 'Faridabad', 'to': 'Noida', 'weight': 25, 'road_type': 'main_road'},
    ]
    
    router.build_graph_from_coordinates(nodes, edges)
    
    # Set some traffic
    router.set_traffic('Delhi', 'Gurgaon', 1.5)  # Moderate traffic
    
    # Find optimal path
    result = router.find_optimal_path('Noida', 'Gurgaon', optimization_mode='balanced')
    
    if result:
        print(f"Optimal Path: {' → '.join(result['path'])}")
        print(f"Distance: {result['distance']:.2f} km")
        print(f"Efficiency: {result['efficiency_score']*100:.1f}%")
        print(f"Visited Nodes: {result['visited_nodes']}")
