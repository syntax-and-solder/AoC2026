import re
import sys
import argparse
from math import floor
from math import sqrt
from pyparsing import line

FILENAME = "./Input.txt"


def ProcessInputfile(filename):
    print(f"Processing input file: {filename}")
    with open(filename, 'r') as f:
        lines = f.readlines()
        print(f"Read {len(lines)} lines from file.")
        result = []
        for line in lines:
            result.append(line.rstrip("\r\n"))
        return result

def ProcessInputfileSingleBarcode(filename):
    print(f"Processing input file: {filename}")
    with open(filename, 'r') as f:
        lines = f.readlines()
        print(f"Read {len(lines)} lines from file.")
        result = ""
        for line in lines:
            result += line.rstrip("\r\n")
        return result

def ProcessBarcodes(barcodes):
    count = 0
    for barcode in barcodes:
        instruction_count = len(barcode)
        for period in range(1, len(barcode) + 1):
            residue_colors = {}
            valid = True
            for index, color in enumerate(barcode):
                if color == '?':
                    continue
                residue = index % period
                if residue in residue_colors and residue_colors[residue] != color:
                    valid = False
                    break
                residue_colors[residue] = color
            if valid:
                instruction_count = period
                break
        count += instruction_count
    return count

def main():
    parser = argparse.ArgumentParser(description="Parse file lines containing numbers.")
    parser.add_argument("filename", help="Input file to parse")
    args = parser.parse_args()

    barcodes = ProcessInputfile(args.filename)
    barcode_string = ProcessInputfileSingleBarcode(args.filename)
    print(barcodes)
    print(barcode_string)

    #count = ProcessBarcodes(barcodes)
    count = ProcessBarcodes([barcode_string])

    print(f"Total count of barcodes instructions: {count}")


if __name__ == "__main__":
    main()