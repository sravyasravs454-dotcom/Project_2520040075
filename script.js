/**
 * Campus Navigation Assistant - Frontend JavaScript
 * Handles user interactions, API calls, and results display
 */

// Global state
const state = {
    locations: [],
    currentRoute: null,
    routes: {
        best: null,
        alternates: [],
        worst: null
    }
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('Initializing Campus Navigation Assistant...');
    initializeApp();
});

/**
 * Initialize the application
 */
async function initializeApp() {
    try {
        // Fetch all available locations
        const response = await fetch('/api/locations');
        const data = await response.json();

        if (data.success) {
            state.locations = data.locations;
            populateSelectFields();
            console.log(`Loaded ${state.locations.length} locations`);
        }
    } catch (error) {
        console.error('Error initializing app:', error);
        showError('Failed to load locations');
    }

    // Attach event listeners
    document.getElementById('findRouteBtn').addEventListener('click', findRoute);
    document.getElementById('source').addEventListener('change', clearError);
    document.getElementById('destination').addEventListener('change', clearError);
}

/**
 * Populate source and destination select fields with locations
 */
function populateSelectFields() {
    const sourceSelect = document.getElementById('source');
    const destSelect = document.getElementById('destination');

    // Clear existing options except default
    sourceSelect.innerHTML = '<option value="">Select starting location...</option>';
    destSelect.innerHTML = '<option value="">Select destination...</option>';

    // Add all locations
    state.locations.forEach(location => {
        const sourceOption = document.createElement('option');
        sourceOption.value = location;
        sourceOption.textContent = location;
        sourceSelect.appendChild(sourceOption);

        const destOption = document.createElement('option');
        destOption.value = location;
        destOption.textContent = location;
        destSelect.appendChild(destOption);
    });
}

/**
 * Find routes between source and destination
 */
async function findRoute() {
    const source = document.getElementById('source').value;
    const destination = document.getElementById('destination').value;

    // Validation
    if (!source) {
        showError('Please select a starting location');
        return;
    }

    if (!destination) {
        showError('Please select a destination');
        return;
    }

    if (source === destination) {
        showError('Source and destination must be different');
        return;
    }

    clearError();
    showLoading(true);

    try {
        const response = await fetch('/api/find-routes', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                source: source,
                destination: destination
            })
        });

        const data = await response.json();

        if (data.success) {
            state.routes = {
                best: data.best_route,
                alternates: data.alternate_routes,
                worst: data.worst_route
            };

            displayResults(data);
            console.log('Routes found successfully', data);
        } else {
            showError(data.error || 'Failed to find routes');
        }
    } catch (error) {
        console.error('Error finding routes:', error);
        showError('An error occurred while finding routes');
    } finally {
        showLoading(false);
    }
}

/**
 * Display results on the page
 */
function displayResults(data) {
    const resultsSection = document.getElementById('resultsSection');
    resultsSection.style.display = 'block';

    // Display best route
    displayBestRoute(data.best_route);

    // Display alternate routes
    displayAlternateRoutes(data.alternate_routes);

    // Display worst route
    if (data.worst_route && data.worst_route.path && data.worst_route.path.length > 0) {
        displayWorstRoute(data.worst_route);
    }

    // Draw visualization
    drawCampusMap(data);

    // Scroll to results
    setTimeout(() => {
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);
}

/**
 * Display best route
 */
function displayBestRoute(bestRoute) {
    document.getElementById('bestDistance').textContent = bestRoute.distance;
    document.getElementById('bestTime').textContent = Math.round(bestRoute.time);
    document.getElementById('bestStairs').textContent = bestRoute.stairs_used.length;

    const pathText = formatPath(bestRoute.path);
    document.getElementById('bestPath').textContent = pathText;

    const transitionsDiv = document.getElementById('bestTransitions');
    transitionsDiv.innerHTML = formatTransitions(bestRoute.floor_transitions);
}

/**
 * Display alternate routes
 */
function displayAlternateRoutes(alternates) {
    const container = document.getElementById('alternateRoutesContainer');
    container.innerHTML = '';

    alternates.forEach((route, index) => {
        const card = document.createElement('div');
        card.className = 'glass alternate-route-card';
        card.innerHTML = `
            <div class="route-badge">🛤️ Alternate Route ${index + 1}</div>
            <div class="route-content">
                <div class="route-stat">
                    <span class="stat-label">Distance</span>
                    <span class="stat-value">${route.distance}</span>
                    <span class="stat-unit">units</span>
                </div>
                <div class="route-stat">
                    <span class="stat-label">Time</span>
                    <span class="stat-value">${Math.round(route.time)}</span>
                    <span class="stat-unit">sec</span>
                </div>
            </div>
            <button class="btn btn-secondary" onclick="toggleAlternateRoute(${index})">View Details</button>
            <div id="altDetails${index}" class="route-details" style="display: none;">
                <p>${formatPath(route.path)}</p>
            </div>
        `;
        container.appendChild(card);
    });
}

/**
 * Display worst (longest) route
 */
function displayWorstRoute(worstRoute) {
    const card = document.getElementById('worstRouteCard');
    card.style.display = 'block';

    document.getElementById('worstDistance').textContent = worstRoute.distance;
    document.getElementById('worstTime').textContent = Math.round(worstRoute.time);

    const pathText = formatPath(worstRoute.path);
    document.getElementById('worstPath').textContent = pathText;
}

/**
 * Format path as readable string
 */
function formatPath(path) {
    if (!path || path.length === 0) {
        return 'No path available';
    }

    return path.join(' → ');
}

/**
 * Format floor transitions
 */
function formatTransitions(transitions) {
    if (!transitions || transitions.length === 0) {
        return '<p style="color: var(--text-secondary);">No floor transitions</p>';
    }

    let html = '<div>';
    transitions.forEach((transition, index) => {
        html += `<div class="transition-item">
                    Floor ${transition.from} → Floor ${transition.to} via ${transition.via}
                 </div>`;
    });
    html += '</div>';

    return html;
}

/**
 * Toggle route details visibility
 */
function toggleRoute(routeType) {
    const detailsId = `${routeType}Details`;
    const element = document.getElementById(detailsId);

    if (element) {
        if (element.style.display === 'none') {
            element.style.display = 'block';
            element.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        } else {
            element.style.display = 'none';
        }
    }
}

/**
 * Toggle alternate route details
 */
function toggleAlternateRoute(index) {
    const detailsId = `altDetails${index}`;
    const element = document.getElementById(detailsId);

    if (element) {
        if (element.style.display === 'none') {
            element.style.display = 'block';
            element.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        } else {
            element.style.display = 'none';
        }
    }
}

/**
 * Show/hide loading animation
 */
function showLoading(show) {
    const btn = document.getElementById('findRouteBtn');
    const btnText = btn.querySelector('.btn-text');
    const btnLoader = btn.querySelector('.btn-loader');

    if (show) {
        btn.disabled = true;
        btnText.style.display = 'none';
        btnLoader.style.display = 'inline';
    } else {
        btn.disabled = false;
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
    }
}

/**
 * Show error message
 */
function showError(message) {
    const errorDiv = document.getElementById('errorMessage');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
}

/**
 * Clear error message
 */
function clearError() {
    const errorDiv = document.getElementById('errorMessage');
    errorDiv.style.display = 'none';
}

/**
 * Draw campus map visualization
 */
function drawCampusMap(data) {
    const svg = document.getElementById('mapVisualization');
    svg.innerHTML = '';

    // SVG dimensions
    const width = svg.clientWidth || 800;
    const height = svg.clientHeight || 500;

    svg.setAttribute('viewBox', `0 0 ${width} ${height}`);

    // Background
    const bg = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    bg.setAttribute('width', width);
    bg.setAttribute('height', height);
    bg.setAttribute('fill', 'rgba(30, 41, 59, 0.2)');
    svg.appendChild(bg);

    // Draw floors (horizontal lines with labels)
    const floors = [-1, 0, 1, 2, 3, 4];
    const floorY = height / 6;

    floors.forEach((floor, index) => {
        const y = (index + 0.5) * floorY;

        // Floor line
        const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
        line.setAttribute('x1', 50);
        line.setAttribute('y1', y);
        line.setAttribute('x2', width - 50);
        line.setAttribute('y2', y);
        line.setAttribute('stroke', 'rgba(148, 163, 184, 0.2)');
        line.setAttribute('stroke-dasharray', '5,5');
        line.setAttribute('stroke-width', '1');
        svg.appendChild(line);

        // Floor label
        const label = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        label.setAttribute('x', 20);
        label.setAttribute('y', y + 5);
        label.setAttribute('font-size', '12');
        label.setAttribute('fill', 'rgba(148, 163, 184, 0.7)');
        label.setAttribute('text-anchor', 'end');
        label.textContent = `F${floor}`;
        svg.appendChild(label);
    });

    // Draw best route
    if (data.best_route && data.best_route.path) {
        drawPath(svg, data.best_route.path, '#10b981', width, height, 3);
    }

    // Draw alternate routes
    if (data.alternate_routes && data.alternate_routes.length > 0) {
        data.alternate_routes.forEach((route, index) => {
            const colors = ['#8b5cf6', '#f59e0b'];
            drawPath(svg, route.path, colors[index % colors.length], width, height, 2, 0.5);
        });
    }

    // Add legend
    drawLegend(svg, width, height);
}

/**
 * Draw a path on the SVG map
 */
function drawPath(svg, path, color, width, height, strokeWidth = 2, opacity = 1) {
    if (!path || path.length < 2) return;

    const positions = getNodePositions(path);
    if (positions.length < 2) return;

    // Scale positions to fit SVG
    const scaled = scalePositions(positions, width - 100, height - 100);

    // Draw polyline
    const polyline = document.createElementNS('http://www.w3.org/2000/svg', 'polyline');
    const points = scaled.map(pos => `${pos.x + 50},${pos.y + 50}`).join(' ');
    polyline.setAttribute('points', points);
    polyline.setAttribute('stroke', color);
    polyline.setAttribute('stroke-width', strokeWidth);
    polyline.setAttribute('fill', 'none');
    polyline.setAttribute('opacity', opacity);
    polyline.setAttribute('stroke-linecap', 'round');
    polyline.setAttribute('stroke-linejoin', 'round');
    svg.appendChild(polyline);

    // Draw nodes
    scaled.forEach((pos, index) => {
        const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        circle.setAttribute('cx', pos.x + 50);
        circle.setAttribute('cy', pos.y + 50);
        circle.setAttribute('r', '4');
        circle.setAttribute('fill', color);
        circle.setAttribute('opacity', opacity);
        svg.appendChild(circle);

        // Start marker
        if (index === 0) {
            const marker = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
            marker.setAttribute('cx', pos.x + 50);
            marker.setAttribute('cy', pos.y + 50);
            marker.setAttribute('r', '8');
            marker.setAttribute('fill', 'none');
            marker.setAttribute('stroke', color);
            marker.setAttribute('stroke-width', '2');
            marker.setAttribute('opacity', opacity);
            svg.appendChild(marker);
        }

        // End marker
        if (index === scaled.length - 1) {
            const marker = document.createElementNS('http://www.w3.org/2000/svg', 'polygon');
            marker.setAttribute('points', `${pos.x + 50},${pos.y + 42} ${pos.x + 46},${pos.y + 58} ${pos.x + 54},${pos.y + 58}`);
            marker.setAttribute('fill', color);
            marker.setAttribute('opacity', opacity);
            svg.appendChild(marker);
        }
    });
}

/**
 * Get positions for route nodes
 */
function getNodePositions(path) {
    // Map node names to simple floor positions
    // This is a simplified visualization
    const positions = [];

    path.forEach((node, index) => {
        const floor = extractFloor(node);
        const x = (index * 60) % 700;
        const y = floor * 70;

        positions.push({ x, y, floor, node });
    });

    return positions;
}

/**
 * Extract floor from node name
 */
function extractFloor(node) {
    if (node.includes('HC0')) return 0;
    if (node.includes('HC1')) return 1;
    if (node.includes('HC2')) return 2;
    if (node.includes('HC3')) return 3;
    if (node.includes('HC4')) return 4;
    if (node.includes('Lab') && !node.includes('HC')) return -1;
    if (node.includes('Canteen') || node.includes('Playground')) return -1;
    if (node.includes('Auditorium')) return 3;
    return 0;
}

/**
 * Scale positions to fit within bounds
 */
function scalePositions(positions, maxWidth, maxHeight) {
    if (positions.length === 0) return [];

    const xs = positions.map(p => p.x);
    const ys = positions.map(p => p.y);

    const minX = Math.min(...xs);
    const maxX = Math.max(...xs);
    const minY = Math.min(...ys);
    const maxY = Math.max(...ys);

    const rangeX = maxX - minX || 1;
    const rangeY = maxY - minY || 1;

    return positions.map(pos => ({
        x: ((pos.x - minX) / rangeX) * maxWidth,
        y: ((pos.y - minY) / rangeY) * maxHeight
    }));
}

/**
 * Draw legend on map
 */
function drawLegend(svg, width, height) {
    const legendX = width - 180;
    const legendY = 20;

    // Legend background
    const bg = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    bg.setAttribute('x', legendX - 10);
    bg.setAttribute('y', legendY - 10);
    bg.setAttribute('width', '160');
    bg.setAttribute('height', '100');
    bg.setAttribute('fill', 'rgba(15, 23, 42, 0.8)');
    bg.setAttribute('stroke', 'rgba(148, 163, 184, 0.3)');
    bg.setAttribute('stroke-width', '1');
    bg.setAttribute('rx', '6');
    svg.appendChild(bg);

    // Legend items
    const items = [
        { color: '#10b981', label: 'Best Route' },
        { color: '#8b5cf6', label: 'Alternate 1' },
        { color: '#f59e0b', label: 'Alternate 2' }
    ];

    let y = legendY;
    items.forEach(item => {
        const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        circle.setAttribute('cx', legendX);
        circle.setAttribute('cy', y + 8);
        circle.setAttribute('r', '3');
        circle.setAttribute('fill', item.color);
        svg.appendChild(circle);

        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', legendX + 15);
        text.setAttribute('y', y + 12);
        text.setAttribute('font-size', '11');
        text.setAttribute('fill', '#cbd5e1');
        text.textContent = item.label;
        svg.appendChild(text);

        y += 25;
    });
}

// Export functions for inline onclick handlers
window.toggleRoute = toggleRoute;
window.toggleAlternateRoute = toggleAlternateRoute;
