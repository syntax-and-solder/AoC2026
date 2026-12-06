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
        # break lines into numbers
        pattern = re.compile(r'^\s*(\d+)\s*$')
        result = []
        for line in lines:
            match = pattern.match(line.strip())
            if match:
                num = int(match.group(1))
                result.append(num)
        return result 

def FillItemNumbers(input, map): 
    # return number of rotations on the dial

    for num in input:
        map[num] = map.get(num, 0) + 1
        print("bin {num} count {count}".format(num=num, count=map.get(num, 0)))

    print("DONE")

def FindHighestThreeItems(map):
    # Find the three items with the highest counts
    sorted_items = sorted(map.items(), key=lambda x: x[1], reverse=True)
    return sorted_items[:3]

def FindLowestThreeItems(map):
    # Find the three items with the lowest counts
    sorted_items = sorted(map.items(), key=lambda x: x[1], reverse=False)
    return sorted_items[:3]

def main():
    parser = argparse.ArgumentParser(description="Parse file lines containing numbers.")
    parser.add_argument("filename", help="Input file to parse")
    args = parser.parse_args()

    numbers = ProcessInputfile(args.filename)
    print(numbers)

    item_map = {}
    FillItemNumbers(numbers, item_map)

    highest_three = FindHighestThreeItems(item_map)
    print("Highest three items:")
    for num, count in highest_three:
        print(f"  {num}: {count}")

    lowest_three = FindLowestThreeItems(item_map)
    print("Lowest three items:")
    for num, count in lowest_three:
        print(f"  {num}: {count}")

    product = highest_three[0][0] * highest_three[1][0] * highest_three[2][0]
    print(f"Product of counts of the three highest items: {product}")

    product = lowest_three[0][0] * lowest_three[1][0] * lowest_three[2][0]
    print(f"Product of counts of the three lowest items: {product}")

if __name__ == "__main__":
    main()