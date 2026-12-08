import argparse
from collections import deque
from math import isqrt


def ProcessInputfile(filename):
    graph = {}
    with open(filename, "r") as input_file:
        for raw_line in input_file:
            line = raw_line.strip()
            if not line:
                continue

            light, connected_lights = line.split("-", 1)
            graph.setdefault(light, set())
            for connected_light in connected_lights.split(","):
                connected_light = connected_light.strip()
                if connected_light:
                    graph[light].add(connected_light)
                    graph.setdefault(connected_light, set()).add(light)
    return graph


def GetDistances(graph, start):
    distances = {start: 0}
    pending = deque([start])
    while pending:
        light = pending.popleft()
        for neighbor in graph[light]:
            if neighbor not in distances:
                distances[neighbor] = distances[light] + 1
                pending.append(neighbor)

    if len(distances) != len(graph):
        raise ValueError("The light connections are not all in one connected grid.")
    return distances


def GenerateMap(graph):
    grid_size = isqrt(len(graph))
    if grid_size * grid_size != len(graph):
        raise ValueError("The number of lights does not form a square grid.")
    if grid_size % 2 == 0:
        raise ValueError("An even-sized grid has no single center light.")

    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError("Expected exactly four corner lights.")

    origin = corners[0]
    origin_distances = GetDistances(graph, origin)
    adjacent_corners = [
        corner
        for corner in corners
        if corner != origin and origin_distances[corner] == grid_size - 1
    ]
    if len(adjacent_corners) != 2:
        raise ValueError("Could not identify the two corners adjacent to the origin.")

    x_corner, y_corner = adjacent_corners
    x_distances = GetDistances(graph, x_corner)
    y_distances = GetDistances(graph, y_corner)
    light_map = [[None for _ in range(grid_size)] for _ in range(grid_size)]

    for light in graph:
        x_numerator = (
            origin_distances[light] - x_distances[light] + grid_size - 1
        )
        y_numerator = (
            origin_distances[light] - y_distances[light] + grid_size - 1
        )
        if x_numerator % 2 or y_numerator % 2:
            raise ValueError(f"Could not assign grid coordinates to light {light}.")

        x = x_numerator // 2
        y = y_numerator // 2
        if not (0 <= x < grid_size and 0 <= y < grid_size):
            raise ValueError(f"Light {light} maps outside the grid.")
        if light_map[y][x] is not None:
            raise ValueError(f"Multiple lights map to grid position ({x}, {y}).")
        light_map[y][x] = light

    if any(light is None for row in light_map for light in row):
        raise ValueError("The connections do not fill every position in the grid.")

    for y, row in enumerate(light_map):
        for x, light in enumerate(row):
            expected_neighbors = {
                light_map[neighbor_y][neighbor_x]
                for neighbor_x, neighbor_y in (
                    (x - 1, y),
                    (x + 1, y),
                    (x, y - 1),
                    (x, y + 1),
                )
                if 0 <= neighbor_x < grid_size and 0 <= neighbor_y < grid_size
            }
            if graph[light] != expected_neighbors:
                raise ValueError(f"Connections for light {light} do not match the grid.")

    return light_map


def main():
    parser = argparse.ArgumentParser(
        description="Reconstruct the light grid from its wire connections."
    )
    parser.add_argument("filename", help="Instruction manual to parse")
    args = parser.parse_args()

    graph = ProcessInputfile(args.filename)
    light_map = GenerateMap(graph)
    cell_width = max(len(light) for row in light_map for light in row)

    for row in light_map:
        print(" ".join(light.rjust(cell_width) for light in row))

    center_light = light_map[len(light_map) // 2][len(light_map) // 2]
    print(f"Center light ID: {center_light}")


if __name__ == "__main__":
    main()
