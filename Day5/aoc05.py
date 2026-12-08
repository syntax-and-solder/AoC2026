import re
import sys
import argparse
from bisect import insort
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
            result.extend(re.findall(r"\[(.*?)\]", line))
        return result

def ApplyOperator(current_number_str, operator):
    print(f"\t\tApplying operator '{operator}' to current number string '{current_number_str}'")
    current_number = int(current_number_str)  # Convert to int based on octal_enabled
    
    if operator == "bksp":
        current_number_str = format(current_number // 10, "d")
        print(f"\t\t\tBackspace applied. New number: {current_number_str}")
        return current_number_str
    
    elif operator == "oct":
        # conver to octal
        current_number_str  = format(current_number, "o")  # Convert to octal string
        print(f"\t\t\tOctal conversion applied. New number: {current_number_str}")
        return current_number_str

    elif "*" == operator[0]:
        # multiply by the number after the *
        multiplier = int(operator[1:])
        current_number *= multiplier
        current_number_str  = format(current_number, "d") 
        print(f"\t\t\tMultiply applied. New number: {current_number_str}")
        return current_number_str

    elif "/" == operator[0]:
        # divide by the number after the /
        divisor = int(operator[1:])
        print(f"\t\t\tDividing {current_number} by {divisor}")
        current_number //= divisor
        current_number_str  = format(current_number, "d") 
        print(f"\t\t\tDivide applied. New number: {current_number_str}")
        return current_number_str

    elif "->" in operator:
        source, destination = operator.split("->", 1)
        source = source.strip()
        destination = destination.strip()
        print(f"\t\t\tReplacing {source} with {destination} in {current_number_str}")

        if source.isdigit() and destination.isdigit():
            current_number_str = current_number_str.replace(source, destination)
        elif (current_number_str == "0"):
            #current_number_str = source
            print(f"\t\t\t Replace nothing, do nothing!!!!")

    else:
        source = operator
        # postpend number to string. 
        print(f"\t\t\tAdd to end {source} to {current_number_str}")
        current_number_str += source
        print(f"\tNew number string: {current_number_str}")


    return current_number_str


def GenerateNumbers(buttons):
    total = 0
    values = []
    for first in buttons:
        first_operator = "0"

        current_number_str = ApplyOperator(first_operator, first)
        if current_number_str == "":
            number = 0
            current_number_str = "0"
            print(f" 1st [{first}]: SKIP")
                
        else:
            number = int(current_number_str)
            if number > 0 and number not in values:
                print(f" 1st [{first}]: ADD")
                total += number
                insort(values, number)

        print(f"1st [{first}]: Current number: {current_number_str}, Total: {total}")
        print(f"Values: {values}")             
        end_of_first = current_number_str

        for second in buttons:
            second_operator = end_of_first

            current_number_str = ApplyOperator(second_operator, second)
            if current_number_str == "":
                number = 0
                current_number_str = "0"
                print(f" 2nd {second}: SKIP")
            else:
                number = int(current_number_str)

                if number > 0 and number not in values:
                    print(f" 2nd {second}: ADD")
                    total += number
                    insort(values, number)

                else:
                    print(f"SKIP ")

            print(f"2nd [{first}][{second}]: Current number: {current_number_str}, Total: {total}")
            print(f"Values: {values}")

            end_of_second = current_number_str

            for third in buttons:
                third_operator = end_of_second
                current_number_str = ApplyOperator(third_operator, third)

                #convert current_number_str to int and add to total
                if current_number_str == "":
                    number = 0
                    current_number_str = "0"
                    print(f" 3rd {third}: SKIP")
                else:
                    number = int(current_number_str)
                    if number > 0 and number not in values:
                        print(f" 3rd {third}: ADD")
                        total += number
                        insort(values, number)

                print(f"3rd [{first}][{second}][{third}]: Current number: {current_number_str}, Total: {total}")
                print(f"Values: {values}")

    
    return total

def GenerateFourDigitNumbersInfinitePresses(buttons):
    values = set()
    visited = set()
    pending = ["0"]

    while pending:
        current_number_str = pending.pop()
        current_number = int(current_number_str)
        if current_number > 9999:
            continue
        if len(current_number_str) > 4:
            current_number_str = str(current_number)

        if current_number_str in visited:
            continue
        visited.add(current_number_str)
        values.add(current_number)

        for button in buttons:
            next_number_str = ApplyOperator(current_number_str, button) or "0"

            if not next_number_str.isdigit():
                continue
            number = int(next_number_str)
            if number <= 9999:
                pending.append(next_number_str)

    print(f"Values: {sorted(values)}")
    return sum(values)


def main():
    parser = argparse.ArgumentParser(description="Parse file lines containing numbers.")
    parser.add_argument("filename", help="Input file to parse")
    args = parser.parse_args()

    operators = ProcessInputfile(args.filename)
    print(operators)


    count = GenerateFourDigitNumbersInfinitePresses(operators)

    print(f"Total count of numbers : {count}")


if __name__ == "__main__":
    main()