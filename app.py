"""
Intelligent Indoor Campus Navigation Assistant
Flask Backend Application
"""

from flask import Flask, render_template, request, jsonify
from graph import BuildingGraph
from astar import AStar
import json

app = Flask(__name__)

# Initialize the building graph
building_graph = BuildingGraph()
astar_pathfinder = AStar(building_graph)


@app.route('/')
def index():
    """Render the main page with navigation UI"""
    return render_template('index.html')


@app.route('/api/locations', methods=['GET'])
def get_locations():
    """
    API endpoint to get all available locations in the building
    Returns JSON list of all rooms, labs, and special areas
    """
    locations = building_graph.get_all_locations()
    return jsonify({
        'success': True,
        'locations': sorted(locations)
    })


@app.route('/api/find-routes', methods=['POST'])
def find_routes():
    """
    API endpoint to find routes between two locations
    Expects JSON with 'source' and 'destination'
    Returns best route, alternate routes, worst route, and visualization data
    """
    try:
        data = request.get_json()
        source = data.get('source')
        destination = data.get('destination')

        # Validation
        if not source or not destination:
            return jsonify({
                'success': False,
                'error': 'Source and destination are required'
            }), 400

        if source == destination:
            return jsonify({
                'success': False,
                'error': 'Source and destination must be different'
            }), 400

        # Check if locations exist
        all_locations = building_graph.get_all_locations()
        if source not in all_locations or destination not in all_locations:
            return jsonify({
                'success': False,
                'error': 'Invalid source or destination location'
            }), 400

        # Find best route using A*
        best_route = astar_pathfinder.find_path(source, destination)

        if not best_route:
            return jsonify({
                'success': False,
                'error': f'No path found between {source} and {destination}'
            }), 404

        # Calculate best route cost and time
        best_distance = astar_pathfinder.calculate_path_distance(best_route)
        best_time = astar_pathfinder.calculate_travel_time(best_route)

        # Find alternate routes
        alternate_routes = astar_pathfinder.find_alternate_routes(
            source, destination, num_alternatives=2
        )

        # Filter out any routes that are identical to the best route
        alternate_routes_data = []
        for alt_route in alternate_routes:
            # Check if this route is different from best route
            if len(alt_route) == len(best_route) and all(n1 == n2 for n1, n2 in zip(alt_route, best_route)):
                continue  # Skip routes identical to best route
            
            # Check if this route is different from previously added alternates
            is_duplicate = False
            for prev_alt in alternate_routes_data:
                if len(alt_route) == len(prev_alt['path']) and all(n1 == n2 for n1, n2 in zip(alt_route, prev_alt['path'])):
                    is_duplicate = True
                    break
            
            if is_duplicate:
                continue  # Skip duplicate routes
            
            alt_distance = astar_pathfinder.calculate_path_distance(alt_route)
            alt_time = astar_pathfinder.calculate_travel_time(alt_route)
            alternate_routes_data.append({
                'path': alt_route,
                'distance': round(alt_distance, 2),
                'time': round(alt_time, 1),
                'stairs_used': get_stairs_used(alt_route)
            })

        # Find worst (longest) route
        worst_route = astar_pathfinder.find_longest_path(source, destination)
        worst_distance = astar_pathfinder.calculate_path_distance(worst_route) if worst_route else 0
        worst_time = astar_pathfinder.calculate_travel_time(worst_route) if worst_route else 0

        # Prepare response
        response = {
            'success': True,
            'source': source,
            'destination': destination,
            'best_route': {
                'path': best_route,
                'distance': round(best_distance, 2),
                'time': round(best_time, 1),
                'stairs_used': get_stairs_used(best_route),
                'floor_transitions': get_floor_transitions(best_route)
            },
            'alternate_routes': alternate_routes_data,
            'worst_route': {
                'path': worst_route,
                'distance': round(worst_distance, 2),
                'time': round(worst_time, 1),
                'stairs_used': get_stairs_used(worst_route),
                'floor_transitions': get_floor_transitions(worst_route)
            } if worst_route else None
        }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500


def get_stairs_used(route):
    """Extract staircase names from route"""
    stairs = set()
    for node in route:
        if 'Staircase' in node:
            stairs.add(node.split('_')[0] + '_' + node.split('_')[1])
    return sorted(list(stairs))


def get_floor_transitions(route):
    """Extract floor transitions from route"""
    transitions = []
    for i in range(len(route) - 1):
        current_floor = extract_floor(route[i])
        next_floor = extract_floor(route[i + 1])
        if current_floor != next_floor and current_floor is not None and next_floor is not None:
            transitions.append({
                'from': current_floor,
                'to': next_floor,
                'via': route[i + 1] if 'Staircase' in route[i + 1] else route[i]
            })
    return transitions


def extract_floor(node):
    """Extract floor number from node name"""
    if node == 'Canteen' or node == 'Playground' or 'Lab' in node and 'HC' not in node:
        return -1
    elif 'HC0' in node:
        return 0
    elif 'HC1' in node:
        return 1
    elif 'HC2' in node:
        return 2
    elif 'HC3' in node:
        return 3
    elif 'HC4' in node:
        return 4
    elif 'Auditorium' in node:
        return 3
    return None


if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)
