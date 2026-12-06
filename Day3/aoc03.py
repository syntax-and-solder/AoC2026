import re
import sys
import argparse
from math import floor

from pyparsing import line

FILENAME = "./Input.txt"


def ProcessInputfile(filename):
    print(f"Processing input file: {filename}")
    with open(filename, 'r') as f:
        lines = f.readlines()
        print(f"Read {len(lines)} lines from file.")
        result = []
        for line in lines:
            row = []
            for char in line.strip():
                row.append(char)
            result.append(row)
        return result


def FindSquareLocationAndSize(map, point_x, point_y, square_locations):
    # Placeholder logic to determine square location and size
    # This function should be implemented based on the specific requirements of the problem
    # For now, we will just return 1 to indicate a square was found
    #square_locations.append((point, 1))  # Example: (location, size)
    radius = 1  # Example radius, replace with actual logic
    count = 0
    while radius + point_x < len(map[0]) and radius + point_y < len(map):
        print(
            f"Checking square at ({point_x}, {point_y}), radius={radius}, "
            f"bounds= {map[point_y][point_x]} {map[point_y][point_x + radius]} "
            f"{map[point_y + radius][point_x]} {map[point_y + radius][point_x + radius]})"
        )
        if map[point_y][point_x + radius] == '#' and map[point_y + radius][point_x] == '#' and map[point_y + radius][point_x + radius] == '#':
            # Found a square of size radius
            print("Found [] at ({x}, {y}) of length {radius}".format(x=point_x, y=point_y, radius=radius))
            square_locations.append(((point_x, point_y), radius))
            count += 1

        radius += 1

    # Done, not let's send back what we found      
    return count


def CountSquarePoints(map_2d): 
    # return number of squares found and a list of their locations/sizes
    square_count = 0
    square_locations = []

    for y, line in enumerate(map_2d):
        for x, point in enumerate(line):
            if point == '#':
                # Add logic to determine square location and size
                print("Found # at ({x}, {y})".format(x=x, y=y))
                square_count += FindSquareLocationAndSize(map_2d, x, y, square_locations)

    return square_count, square_locations


def main():
    parser = argparse.ArgumentParser(description="Parse file lines containing numbers.")
    parser.add_argument("filename", help="Input file to parse")
    args = parser.parse_args()

    map = ProcessInputfile(args.filename)
    print(map)

    count, locations = CountSquarePoints(map)
    print (locations)
    print("Final square count {count}".format(count =count))


if __name__ == "__main__":
    main()