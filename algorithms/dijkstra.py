"""
Green Route AI - Dijkstra's Algorithm Implementation
Finds the shortest path between two nodes in a weighted graph.
"""
import heapq
from typing import Dict, List, Tuple, Optional
import math


class DijkstraRouter:
    """
    Implementation of Dijkstra's Shortest Path Algorithm
    
    This algorithm guarantees finding the shortest path in a weighted graph
    where all edge weights are non-negative.
    
    Time Complexity: O((V + E) log V) with priority queue
    Space Complexity: O(V)
    """
    
    def __init__(self):
        self.graph: Dict[str, List[Tuple[str, float]]] = {}
        self.coordinates: Dict[str, Tuple[float, float]] = {}
    
    def add_node(self, node_id: str, lat: float, lon: float):
        """Add a node with coordinates to the graph"""
        if node_id not in self.graph:
            self.graph[node_id] = []
        self.coordinates[node_id] = (lat, lon)
    
    def add_edge(self, from_node: str, to_node: str, weight: float, bidirectional: bool = True):
        """Add a weighted edge between two nodes"""
        if from_node not in self.graph:
            self.graph[from_node] = []
        if to_node not in self.graph:
            self.graph[to_node] = []
        
        self.graph[from_node].append((to_node, weight))
        
        if bidirectional:
            self.graph[to_node].append((from_node, weight))
    
    def calculate_distance(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        """
        Calculate distance between two coordinates using Haversine formula
        Returns distance in kilometers
        """
        lat1, lon1 = math.radians(coord1[0]), math.radians(coord1[1])
        lat2, lon2 = math.radians(coord2[0]), math.radians(coord2[1])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Earth's radius in kilometers
        r = 6371
        
        return c * r
    
    def build_graph_from_coordinates(self, nodes: List[Dict], edges: List[Dict] = None):
        """
        Build graph from a list of coordinate nodes
        
        nodes: [{'id': 'A', 'lat': 28.5355, 'lon': 77.3910}, ...]
        edges: [{'from': 'A', 'to': 'B', 'weight': 5.0}, ...] (optional)
        """
        # Add all nodes
        for node in nodes:
            self.add_node(node['id'], node['lat'], node['lon'])
        
        # If edges provided, use them
        if edges:
            for edge in edges:
                self.add_edge(edge['from'], edge['to'], edge['weight'])
        else:
            # Auto-connect nearby nodes (within threshold)
            threshold = 50  # km
            node_ids = list(self.coordinates.keys())
            
            for i, node1 in enumerate(node_ids):
                for node2 in node_ids[i+1:]:
                    dist = self.calculate_distance(
                        self.coordinates[node1],
                        self.coordinates[node2]
                    )
                    if dist <= threshold:
                        self.add_edge(node1, node2, dist)
    
    def find_shortest_path(self, start: str, end: str) -> Optional[Dict]:
        """
        Find the shortest path from start to end using Dijkstra's algorithm
        
        Returns:
            {
                'path': ['A', 'B', 'C'],
                'distance': 15.5,
                'visited_nodes': 10,
                'steps': [...]  # For visualization
            }
        """
        if start not in self.graph or end not in self.graph:
            return None
        
        # Priority queue: (distance, node)
        pq = [(0, start)]
        
        # Distance from start to each node
        distances = {node: float('infinity') for node in self.graph}
        distances[start] = 0
        
        # Previous node in optimal path
        previous = {node: None for node in self.graph}
        
        # Visited nodes
        visited = set()
        
        # Steps for visualization
        steps = []
        
        while pq:
            current_distance, current_node = heapq.heappop(pq)
            
            # Skip if already visited
            if current_node in visited:
                continue
            
            visited.add(current_node)
            
            # Record step for visualization
            steps.append({
                'node': current_node,
                'distance': current_distance,
                'coordinates': self.coordinates.get(current_node)
            })
            
            # Found the destination
            if current_node == end:
                break
            
            # Explore neighbors
            for neighbor, weight in self.graph[current_node]:
                if neighbor in visited:
                    continue
                
                new_distance = current_distance + weight
                
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    previous[neighbor] = current_node
                    heapq.heappush(pq, (new_distance, neighbor))
        
        # Reconstruct path
        if distances[end] == float('infinity'):
            return None
        
        path = []
        current = end
        while current is not None:
            path.append(current)
            current = previous[current]
        path.reverse()
        
        # Get coordinates for the path
        path_coordinates = [
            self.coordinates[node] for node in path
            if node in self.coordinates
        ]
        
        return {
            'path': path,
            'path_coordinates': path_coordinates,
            'distance': distances[end],
            'visited_nodes': len(visited),
            'steps': steps,
            'algorithm': 'dijkstra'
        }
    
    def find_all_paths(self, start: str, end: str, max_paths: int = 3) -> List[Dict]:
        """
        Find multiple paths (for comparison/alternatives)
        Uses modified Dijkstra with path exclusion
        """
        paths = []
        excluded_edges = set()
        
        for _ in range(max_paths):
            result = self._find_path_with_exclusions(start, end, excluded_edges)
            
            if result is None:
                break
            
            paths.append(result)
            
            # Exclude edges from this path for next iteration
            path = result['path']
            for i in range(len(path) - 1):
                excluded_edges.add((path[i], path[i+1]))
        
        return paths
    
    def _find_path_with_exclusions(self, start: str, end: str, excluded_edges: set) -> Optional[Dict]:
        """Find path avoiding certain edges"""
        if start not in self.graph or end not in self.graph:
            return None
        
        pq = [(0, start)]
        distances = {node: float('infinity') for node in self.graph}
        distances[start] = 0
        previous = {node: None for node in self.graph}
        visited = set()
        
        while pq:
            current_distance, current_node = heapq.heappop(pq)
            
            if current_node in visited:
                continue
            
            visited.add(current_node)
            
            if current_node == end:
                break
            
            for neighbor, weight in self.graph[current_node]:
                if neighbor in visited:
                    continue
                
                # Skip excluded edges
                if (current_node, neighbor) in excluded_edges:
                    continue
                
                new_distance = current_distance + weight
                
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    previous[neighbor] = current_node
                    heapq.heappush(pq, (new_distance, neighbor))
        
        if distances[end] == float('infinity'):
            return None
        
        path = []
        current = end
        while current is not None:
            path.append(current)
            current = previous[current]
        path.reverse()
        
        path_coordinates = [
            self.coordinates[node] for node in path
            if node in self.coordinates
        ]
        
        return {
            'path': path,
            'path_coordinates': path_coordinates,
            'distance': distances[end],
            'algorithm': 'dijkstra'
        }


# Example usage and testing
if __name__ == "__main__":
    # Create router
    router = DijkstraRouter()
    
    # Example: Delhi NCR nodes
    nodes = [
        {'id': 'Noida', 'lat': 28.5355, 'lon': 77.3910},
        {'id': 'Delhi', 'lat': 28.6139, 'lon': 77.2090},
        {'id': 'Gurgaon', 'lat': 28.4595, 'lon': 77.0266},
        {'id': 'Faridabad', 'lat': 28.4089, 'lon': 77.3178},
        {'id': 'Ghaziabad', 'lat': 28.6692, 'lon': 77.4538}
    ]
    
    # Example edges with distances
    edges = [
        {'from': 'Noida', 'to': 'Delhi', 'weight': 20},
        {'from': 'Noida', 'to': 'Ghaziabad', 'weight': 15},
        {'from': 'Delhi', 'to': 'Gurgaon', 'weight': 30},
        {'from': 'Delhi', 'to': 'Ghaziabad', 'weight': 25},
        {'from': 'Gurgaon', 'to': 'Faridabad', 'weight': 35},
        {'from': 'Faridabad', 'to': 'Noida', 'weight': 25},
    ]
    
    router.build_graph_from_coordinates(nodes, edges)
    
    # Find shortest path
    result = router.find_shortest_path('Noida', 'Gurgaon')
    
    if result:
        print(f"Shortest Path: {' → '.join(result['path'])}")
        print(f"Total Distance: {result['distance']} km")
        print(f"Visited Nodes: {result['visited_nodes']}")
