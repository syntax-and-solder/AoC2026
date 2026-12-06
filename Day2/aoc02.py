import re
import sys
import argparse
from math import floor

FILENAME = "./Input.txt"


def ProcessInputfile(filename):
    print(f"Processing input file: {filename}")
    with open(filename, 'r') as f:
        lines = f.readlines()
        print(f"Read {len(lines)} lines from file.")
        result = []
        for line in lines:
            for char in line.strip():
                result.append(char)
        return result 

def ArrangeInputs(input):
    # Arrange values in the requested r, v, b, g, y, o order.
    map_order = ['r', 'v', 'b', 'g', 'y', 'o']
    order = {char: index for index, char in enumerate(map_order)}
    return sorted(input, key=lambda char: order.get(char, len(map_order)))

def TravelWayPoints(input, map): 
    # return number of rotations on the dial
    current_map_index = 0
    current_distance = 0

    for point in input:
        old_map_index = current_map_index
        if map[current_map_index] == point:
            current_distance += 6
        else:
            current_map_index = (current_map_index + 1) % len(map)
            current_distance += 1
            print("check {point}  old {index} total distance {distance}".format(point=point, index=map[old_map_index], distance=current_distance))
            while map[current_map_index] != point:
                current_map_index = (current_map_index + 1) % len(map)
                current_distance += 1
                print("check lopp {point}  old {index} total distance {distance}".format(point=point, index=map[old_map_index], distance=current_distance))
                            
  
        print("new {point}  old {index} total distance {distance}".format(point=point, index=map[old_map_index], distance=current_distance))

    print("DONE with total distance: {distance}".format(distance=current_distance))
    return current_distance


def main():
    parser = argparse.ArgumentParser(description="Parse file lines containing numbers.")
    parser.add_argument("filename", help="Input file to parse")
    args = parser.parse_args()

    inputs = ArrangeInputs(ProcessInputfile(args.filename))
    print(inputs)

    item_map = ['r', 'o', 'y', 'g', 'b', 'v']
    distance = TravelWayPoints(inputs, item_map)
    print("DONE with total distance: {distance}".format(distance=distance))


if __name__ == "__main__":
    main()