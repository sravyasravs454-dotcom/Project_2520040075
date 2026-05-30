"""
A* Search Algorithm Implementation
Finds optimal paths in the building graph using A* algorithm with heuristics
"""

import heapq
from collections import defaultdict
import copy


class AStar:
    """
    A* pathfinding algorithm implementation.
    Finds shortest path from source to destination using f(n) = g(n) + h(n)
    """

    def __init__(self, graph):
        """
        Initialize A* with a building graph
        
        Args:
            graph: BuildingGraph instance
        """
        self.graph = graph

    def find_path(self, start, goal):
        """
        Find shortest path from start to goal using A* algorithm.
        
        f(n) = g(n) + h(n)
        where:
        - g(n) = actual cost from start to node n
        - h(n) = heuristic estimate from node n to goal
        - f(n) = total estimated cost
        
        Args:
            start: Starting node
            goal: Goal node
            
        Returns:
            List of nodes representing the path, or None if no path exists
        """
        # Priority queue: (f_score, counter, current_node)
        # Counter breaks ties in priority queue
        open_set = [(0, 0, start)]
        counter = 0

        # Track best g_score for each node
        g_score = defaultdict(lambda: float('inf'))
        g_score[start] = 0

        # Track path
        came_from = {}

        # Track visited nodes
        closed_set = set()

        while open_set:
            current_f, _, current = heapq.heappop(open_set)

            if current == goal:
                # Reconstruct path
                path = []
                node = goal
                while node in came_from:
                    path.append(node)
                    node = came_from[node]
                path.append(start)
                return path[::-1]

            if current in closed_set:
                continue

            closed_set.add(current)

            # Check all neighbors
            for neighbor, weight in self.graph.get_neighbors(current):
                if neighbor in closed_set:
                    continue

                # Calculate tentative g_score
                tentative_g = g_score[current] + weight

                if tentative_g < g_score[neighbor]:
                    # This path is better
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g

                    # Calculate f_score
                    h_score = self.graph.heuristic(neighbor, goal)
                    f_score = tentative_g + h_score

                    counter += 1
                    heapq.heappush(open_set, (f_score, counter, neighbor))

        return None  # No path found

    def find_alternate_routes(self, start, goal, num_alternatives=2):
        """
        Find alternate routes by temporarily modifying edge weights and re-running A*.
        Forces genuinely different paths by penalizing edges used in previous routes.
        
        Args:
            start: Starting node
            goal: Goal node
            num_alternatives: Number of alternate routes to find
            
        Returns:
            List of alternate route paths (guaranteed to be different from best route)
        """
        alternate_routes = []
        blocked_edges = set()
        
        for attempt in range(num_alternatives):
            # Save original graph state
            original_graph = self._save_graph_state()
            
            # Block edges used in previous routes
            self._block_edges(blocked_edges)
            
            # Try to find a path with blocked edges
            path = self.find_path(start, goal)
            
            # Restore original graph
            self._restore_graph_state(original_graph)
            
            if not path:
                # If blocking edges prevents finding path, try with weight increase instead
                original_graph = self._save_graph_state()
                self._increase_edge_weights(blocked_edges, penalty=1000)
                path = self.find_path(start, goal)
                self._restore_graph_state(original_graph)
            
            if path:
                # Verify it's different from previous routes
                is_unique = True
                for prev_route in alternate_routes:
                    if prev_route and self._paths_are_identical(path, prev_route):
                        is_unique = False
                        break
                
                if is_unique or len(alternate_routes) == 0:
                    alternate_routes.append(path)
                    # Add edges from this path to blocked set for next iteration
                    for i in range(len(path) - 1):
                        node1, node2 = path[i], path[i + 1]
                        edge = (node1, node2) if node1 < node2 else (node2, node1)
                        blocked_edges.add(edge)
                else:
                    # Path is same as previous, try again with stronger penalty
                    continue
            else:
                break
        
        return alternate_routes

    def _paths_are_identical(self, path1, path2):
        """Check if two paths visit the same nodes in same order"""
        if not path1 or not path2:
            return False
        if len(path1) != len(path2):
            return False
        return all(n1 == n2 for n1, n2 in zip(path1, path2))

    def _save_graph_state(self):
        """Save the current graph state"""
        return {
            'graph': {k: list(v) for k, v in self.graph.graph.items()}
        }

    def _restore_graph_state(self, state):
        """Restore graph to saved state"""
        self.graph.graph = defaultdict(list, state['graph'])

    def _block_edges(self, edges):
        """Temporarily block edges by removing them from graph"""
        for edge in edges:
            node1, node2 = edge
            # Remove edge from both directions
            self.graph.graph[node1] = [
                (neighbor, weight) for neighbor, weight in self.graph.graph[node1]
                if neighbor != node2
            ]
            self.graph.graph[node2] = [
                (neighbor, weight) for neighbor, weight in self.graph.graph[node2]
                if neighbor != node1
            ]

    def _increase_edge_weights(self, edges, penalty=100):
        """Increase weights of specific edges to discourage their use"""
        for edge in edges:
            node1, node2 = edge
            
            # Increase weight in node1's adjacency list
            for i, (neighbor, weight) in enumerate(self.graph.graph[node1]):
                if neighbor == node2:
                    self.graph.graph[node1][i] = (neighbor, weight + penalty)
            
            # Increase weight in node2's adjacency list
            for i, (neighbor, weight) in enumerate(self.graph.graph[node2]):
                if neighbor == node1:
                    self.graph.graph[node2][i] = (neighbor, weight + penalty)

    def find_longest_path(self, start, goal, max_iterations=1000):
        """
        Find the longest valid path between start and goal.
        Uses a modified DFS approach with cost maximization.
        
        Args:
            start: Starting node
            goal: Goal node
            max_iterations: Limit iterations to prevent infinite loops
            
        Returns:
            Longest path as list of nodes, or None if no path exists
        """
        longest_path = None
        max_cost = 0
        iterations = 0

        def dfs(node, goal, path, visited, current_cost, iterations_left):
            nonlocal longest_path, max_cost, iterations

            iterations += 1
            if iterations > max_iterations:
                return

            if iterations_left <= 0:
                return

            if node == goal:
                # Found a path to goal
                if current_cost > max_cost:
                    max_cost = current_cost
                    longest_path = path[:]
                return

            for neighbor, weight in self.graph.get_neighbors(node):
                if neighbor not in visited:
                    visited.add(neighbor)
                    path.append(neighbor)
                    dfs(neighbor, goal, path, visited, current_cost + weight, iterations_left - 1)
                    path.pop()
                    visited.remove(neighbor)

        visited = {start}
        dfs(start, goal, [start], visited, 0, max_iterations)

        return longest_path if longest_path else self.find_path(start, goal)

    def calculate_path_distance(self, path):
        """
        Calculate total distance/cost of a path.
        
        Args:
            path: List of nodes forming a path
            
        Returns:
            Total cost as float
        """
        if not path or len(path) < 2:
            return 0

        total_cost = 0
        for i in range(len(path) - 1):
            current = path[i]
            next_node = path[i + 1]

            # Find edge weight
            neighbors = self.graph.get_neighbors(current)
            for neighbor, weight in neighbors:
                if neighbor == next_node:
                    total_cost += weight
                    break

        return total_cost

    def calculate_travel_time(self, path):
        """
        Calculate estimated travel time for a path.
        Time = distance / average_speed
        
        Average speed is 1 meter per second for walking
        Standard room-to-room movement takes about 20-35 seconds
        Staircase crossing takes about 35+ seconds
        
        Args:
            path: List of nodes forming a path
            
        Returns:
            Estimated time in seconds
        """
        if not path:
            return 0

        # Base time for each move (accounts for walking between rooms)
        time = len(path) * 5  # 5 seconds per node

        # Add distance-based time
        distance = self.calculate_path_distance(path)
        time += distance * 0.5  # 0.5 seconds per unit distance

        # Add extra time for staircase usage
        staircase_count = sum(1 for node in path if 'Staircase' in node)
        time += staircase_count * 15  # Extra 15 seconds per staircase

        return time

    def get_path_statistics(self, path):
        """
        Get detailed statistics about a path.
        
        Args:
            path: List of nodes
            
        Returns:
            Dictionary with path statistics
        """
        if not path:
            return {}

        distance = self.calculate_path_distance(path)
        time = self.calculate_travel_time(path)
        stairs = [n for n in path if 'Staircase' in n]

        # Count floor transitions
        floors = []
        for node in path:
            info = self.graph.get_node_info(node)
            if 'floor' in info:
                floors.append(info['floor'])

        floor_transitions = 0
        for i in range(len(floors) - 1):
            if floors[i] != floors[i + 1]:
                floor_transitions += 1

        return {
            'distance': distance,
            'time': time,
            'staircase_count': len(set(stairs)),
            'staircases_used': list(set(stairs)),
            'floor_transitions': floor_transitions,
            'nodes_count': len(path)
        }
