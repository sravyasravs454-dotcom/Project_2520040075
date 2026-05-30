"""
Building Graph Representation
Defines the campus building structure as a weighted graph
"""

from collections import defaultdict
import math


class BuildingGraph:
    """
    Represents the building as a weighted graph.
    Nodes: Rooms, staircases, special areas
    Edges: Connections between rooms/staircases with weights (distance/cost)
    """

    def __init__(self):
        """Initialize the building graph with all floors and connections"""
        self.graph = defaultdict(list)  # Adjacency list: node -> [(neighbor, weight), ...]
        self.positions = {}  # Node positions for visualization: node -> (x, y, floor)
        self.node_info = {}  # Additional info about nodes: node -> {type, floor, ...}

        # Build the complete building graph
        self._create_basement_floor()
        self._create_ground_floor()
        self._create_first_floor()
        self._create_second_floor()
        self._create_third_floor()
        self._create_fourth_floor()
        self._create_staircases()
        self._create_floor_connections()

    def _create_basement_floor(self):
        """Create basement floor (-1) with rooms and special areas"""
        basement_rooms = {
            'Canteen': (100, 500, -1),
            'Playground': (400, 500, -1),
            'Lab14': (100, 300, -1),
            'Lab15': (200, 300, -1),
            'Lab8': (300, 300, -1),
        }

        for room, pos in basement_rooms.items():
            self.positions[room] = pos
            self.node_info[room] = {'type': 'special', 'floor': -1}

        # Connect basement rooms (within floor)
        self._connect_adjacent_rooms(
            ['Canteen', 'Playground'],
            weight=50  # Special areas are further apart
        )
        self._connect_adjacent_rooms(
            ['Lab14', 'Lab15', 'Lab8'],
            weight=30
        )

    def _create_ground_floor(self):
        """Create ground floor (0) with rooms HC001-HC008"""
        ground_rooms = {}
        x_positions = [50, 150, 250, 350, 450, 550, 650, 750]

        for i in range(1, 9):
            room = f'HC00{i}'
            ground_rooms[room] = (x_positions[i - 1], 200, 0)

        for room, pos in ground_rooms.items():
            self.positions[room] = pos
            room_num = int(room[2:])
            is_lab = room_num == 8
            self.node_info[room] = {
                'type': 'laboratory' if is_lab else 'classroom',
                'floor': 0
            }

        # Connect adjacent rooms on ground floor
        rooms_list = [f'HC00{i}' for i in range(1, 9)]
        self._connect_adjacent_rooms(rooms_list, weight=20)

    def _create_first_floor(self):
        """Create first floor (1) with rooms HC101-HC112"""
        first_rooms = {}
        x_positions = [50, 150, 250, 350, 450, 550, 650, 750, 850, 950, 1050, 1150]

        for i in range(1, 13):
            room = f'HC1{i:02d}'
            first_rooms[room] = (x_positions[i - 1], 200, 1)

        for room, pos in first_rooms.items():
            self.positions[room] = pos
            room_num = int(room[3:])
            is_lab = room_num == 8
            self.node_info[room] = {
                'type': 'laboratory' if is_lab else 'classroom',
                'floor': 1
            }

        # Connect adjacent rooms on first floor
        rooms_list = [f'HC1{i:02d}' for i in range(1, 13)]
        self._connect_adjacent_rooms(rooms_list, weight=20)

    def _create_second_floor(self):
        """Create second floor (2) with rooms HC201-HC212"""
        second_rooms = {}
        x_positions = [50, 150, 250, 350, 450, 550, 650, 750, 850, 950, 1050, 1150]

        for i in range(1, 13):
            room = f'HC2{i:02d}'
            second_rooms[room] = (x_positions[i - 1], 200, 2)

        for room, pos in second_rooms.items():
            self.positions[room] = pos
            self.node_info[room] = {'type': 'classroom', 'floor': 2}

        # Connect adjacent rooms on second floor
        rooms_list = [f'HC2{i:02d}' for i in range(1, 13)]
        self._connect_adjacent_rooms(rooms_list, weight=20)

    def _create_third_floor(self):
        """Create third floor (3) with rooms HC301-HC312 and Auditorium"""
        third_rooms = {}
        x_positions = [50, 150, 250, 350, 450, 550, 650, 750, 850, 950, 1050, 1150]

        for i in range(1, 13):
            room = f'HC3{i:02d}'
            third_rooms[room] = (x_positions[i - 1], 200, 3)

        # Add Auditorium
        third_rooms['Auditorium'] = (700, 400, 3)

        for room, pos in third_rooms.items():
            self.positions[room] = pos
            room_type = 'special' if room == 'Auditorium' else 'classroom'
            self.node_info[room] = {'type': room_type, 'floor': 3}

        # Connect adjacent rooms on third floor
        rooms_list = [f'HC3{i:02d}' for i in range(1, 13)]
        self._connect_adjacent_rooms(rooms_list, weight=20)

        # Connect Auditorium to nearby rooms
        self._add_edge('HC306', 'Auditorium', 40)
        self._add_edge('HC307', 'Auditorium', 40)

    def _create_fourth_floor(self):
        """Create fourth floor (4) with rooms HC401-HC412"""
        fourth_rooms = {}
        x_positions = [50, 150, 250, 350, 450, 550, 650, 750, 850, 950, 1050, 1150]

        for i in range(1, 13):
            room = f'HC4{i:02d}'
            fourth_rooms[room] = (x_positions[i - 1], 200, 4)

        for room, pos in fourth_rooms.items():
            self.positions[room] = pos
            self.node_info[room] = {'type': 'classroom', 'floor': 4}

        # Connect adjacent rooms on fourth floor
        rooms_list = [f'HC4{i:02d}' for i in range(1, 13)]
        self._connect_adjacent_rooms(rooms_list, weight=20)

    def _create_staircases(self):
        """Create staircases connecting floors"""
        # Staircase A - near 01 series rooms
        staircase_a_positions = {
            'Staircase_A_0': (50, 400, 0),
            'Staircase_A_1': (50, 400, 1),
            'Staircase_A_2': (50, 400, 2),
            'Staircase_A_3': (50, 400, 3),
            'Staircase_A_4': (50, 400, 4),
        }

        # Staircase B - between 02 and 03 rooms
        staircase_b_positions = {
            'Staircase_B_0': (350, 400, 0),
            'Staircase_B_1': (350, 400, 1),
            'Staircase_B_2': (350, 400, 2),
            'Staircase_B_3': (350, 400, 3),
            'Staircase_B_4': (350, 400, 4),
        }

        # Staircase C - near 07 series rooms
        staircase_c_positions = {
            'Staircase_C_0': (650, 400, 0),
            'Staircase_C_1': (650, 400, 1),
            'Staircase_C_2': (650, 400, 2),
            'Staircase_C_3': (650, 400, 3),
            'Staircase_C_4': (650, 400, 4),
        }

        # Add all staircase positions and info
        for staircase_dict in [staircase_a_positions, staircase_b_positions, staircase_c_positions]:
            for staircase, pos in staircase_dict.items():
                self.positions[staircase] = pos
                self.node_info[staircase] = {'type': 'staircase', 'floor': pos[2]}

    def _create_floor_connections(self):
        """Connect rooms to staircases and staircases between floors"""
        # Connect Ground Floor to Staircases A, B, C
        self._add_edge('HC001', 'Staircase_A_0', 30)
        self._add_edge('HC003', 'Staircase_B_0', 30)
        self._add_edge('HC007', 'Staircase_C_0', 30)

        # Connect First Floor to Staircases
        self._add_edge('HC101', 'Staircase_A_1', 30)
        self._add_edge('HC103', 'Staircase_B_1', 30)
        self._add_edge('HC107', 'Staircase_C_1', 30)

        # Connect Second Floor to Staircases
        self._add_edge('HC201', 'Staircase_A_2', 30)
        self._add_edge('HC203', 'Staircase_B_2', 30)
        self._add_edge('HC207', 'Staircase_C_2', 30)

        # Connect Third Floor to Staircases
        self._add_edge('HC301', 'Staircase_A_3', 30)
        self._add_edge('HC303', 'Staircase_B_3', 30)
        self._add_edge('HC307', 'Staircase_C_3', 30)

        # Connect Fourth Floor to Staircases
        self._add_edge('HC401', 'Staircase_A_4', 30)
        self._add_edge('HC403', 'Staircase_B_4', 30)
        self._add_edge('HC407', 'Staircase_C_4', 30)

        # Connect Basement to Staircase A (since it's central)
        self._add_edge('Lab14', 'Staircase_A_-1', 40)
        self._add_edge('Canteen', 'Staircase_A_-1', 50)

        # Add basement staircase positions
        self.positions['Staircase_A_-1'] = (50, 400, -1)
        self.node_info['Staircase_A_-1'] = {'type': 'staircase', 'floor': -1}

        # Connect staircases vertically (between floors)
        self._connect_staircases_vertically()

    def _connect_staircases_vertically(self):
        """Connect staircase nodes vertically between floors"""
        # Staircase A connections
        for floor in range(-1, 4):
            current = f'Staircase_A_{floor}'
            next_floor = f'Staircase_A_{floor + 1}'
            self._add_edge(current, next_floor, 35)  # Weight for vertical movement

        # Staircase B connections
        for floor in range(0, 4):
            current = f'Staircase_B_{floor}'
            next_floor = f'Staircase_B_{floor + 1}'
            self._add_edge(current, next_floor, 35)

        # Staircase C connections
        for floor in range(0, 4):
            current = f'Staircase_C_{floor}'
            next_floor = f'Staircase_C_{floor + 1}'
            self._add_edge(current, next_floor, 35)

    def _connect_adjacent_rooms(self, rooms_list, weight=20):
        """Connect adjacent rooms in a list"""
        for i in range(len(rooms_list) - 1):
            self._add_edge(rooms_list[i], rooms_list[i + 1], weight)

    def _add_edge(self, node1, node2, weight):
        """Add bidirectional edge between two nodes"""
        self.graph[node1].append((node2, weight))
        self.graph[node2].append((node1, weight))

    def get_neighbors(self, node):
        """Get all neighbors of a node with their edge weights"""
        return self.graph.get(node, [])

    def get_all_locations(self):
        """Get all room/location names in the building"""
        return list(self.positions.keys())

    def get_node_position(self, node):
        """Get the (x, y, floor) position of a node"""
        return self.positions.get(node)

    def get_node_info(self, node):
        """Get information about a node"""
        return self.node_info.get(node, {})

    def heuristic(self, node1, node2):
        """
        Heuristic function for A* search.
        Uses Euclidean distance with a floor penalty.
        """
        pos1 = self.positions.get(node1)
        pos2 = self.positions.get(node2)

        if not pos1 or not pos2:
            return 0

        x1, y1, floor1 = pos1
        x2, y2, floor2 = pos2

        # Euclidean distance in 2D space
        distance = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

        # Add penalty for floor difference (staircase cost)
        floor_penalty = abs(floor2 - floor1) * 40

        return distance + floor_penalty
