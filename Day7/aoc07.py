import argparse
import re
from fractions import Fraction


EXACT_PATTERN = re.compile(
    r"^(?P<name>[A-Za-z0-9]+) is at (?P<x>-?\d+),(?P<y>-?\d+)$"
)
RELATIVE_PATTERN = re.compile(
    r"^(?P<name>[A-Za-z0-9]+) is (?P<dx>[+-]\d+),(?P<dy>[+-]\d+) "
    r"from (?P<reference>[A-Za-z0-9]+)$"
)
BETWEEN_PATTERN = re.compile(
    r"^(?P<name>[A-Za-z0-9]+) is between "
    r"(?P<first>[A-Za-z0-9]+) and (?P<second>[A-Za-z0-9]+)$"
)
DEFAULT_TARGETS = ("SHOVEL", "X")


def ProcessInputfile(filename):
    exact = []
    relative = []
    vague = []

    with open(filename, "r", encoding="utf-8") as input_file:
        for line_number, raw_line in enumerate(input_file, start=1):
            line = raw_line.strip()
            if not line:
                continue

            match = EXACT_PATTERN.fullmatch(line)
            if match:
                exact.append(
                    (
                        match.group("name"),
                        int(match.group("x")),
                        int(match.group("y")),
                    )
                )
                continue

            match = RELATIVE_PATTERN.fullmatch(line)
            if match:
                relative.append(
                    (
                        match.group("name"),
                        int(match.group("dx")),
                        int(match.group("dy")),
                        match.group("reference"),
                    )
                )
                continue

            match = BETWEEN_PATTERN.fullmatch(line)
            if match:
                vague.append(
                    (
                        match.group("name"),
                        match.group("first"),
                        match.group("second"),
                    )
                )
                continue

            raise ValueError(
                f"Unrecognized coordinate instruction on line {line_number}: {line}"
            )

    return exact, relative, vague


def PrintCoordinates(exact, relative, vague):
    print("[EXACT COORDINATES]")
    for name, x, y in exact:
        print(f"[{name.upper()}] ({x}, {y})")

    print("\n[RELATIVE COORDINATES]")
    for name, dx, dy, reference in relative:
        print(
            f"[{name.upper()}] ({dx:+d}, {dy:+d}) "
            f"relative to [{reference.upper()}]"
        )

    print("\n[VAGUE - BETWEEN TWO POINTS]")
    for name, first, second in vague:
        print(
            f"[{name.upper()}] between [{first.upper()}] "
            f"and [{second.upper()}]"
        )


def PrintSummary(exact, relative, vague):
    print(
        f"\nSummary: {len(exact)} exact, "
        f"{len(relative)} relative, {len(vague)} vague"
    )


def ResolveCoordinates(exact, relative, vague, targets):
    names = {
        name for name, _, _ in exact
    } | {
        location
        for name, _, _, reference in relative
        for location in (name, reference)
    } | {
        location
        for name, first, second in vague
        for location in (name, first, second)
    }
    indexes = {name: index for index, name in enumerate(sorted(names))}
    equations = []

    def add_equation(coefficients, x, y):
        row = {
            index: Fraction(value)
            for index, value in coefficients.items()
            if value
        }
        equations.append((row, (Fraction(x), Fraction(y))))

    for name, x, y in exact:
        add_equation({indexes[name]: 1}, x, y)

    for name, dx, dy, reference in relative:
        add_equation(
            {indexes[name]: 1, indexes[reference]: -1},
            dx,
            dy,
        )

    for name, first, second in vague:
        add_equation(
            {
                indexes[name]: 2,
                indexes[first]: -1,
                indexes[second]: -1,
            },
            0,
            0,
        )

    basis = {}
    for row, (x, y) in equations:
        while row:
            pivot = min(row)
            if pivot not in basis:
                divisor = row[pivot]
                basis[pivot] = (
                    {index: value / divisor for index, value in row.items()},
                    (x / divisor, y / divisor),
                )
                break

            basis_row, (basis_x, basis_y) = basis[pivot]
            factor = row[pivot]
            for index, value in basis_row.items():
                updated = row.get(index, Fraction(0)) - factor * value
                if updated:
                    row[index] = updated
                else:
                    row.pop(index, None)
            x -= factor * basis_x
            y -= factor * basis_y
        else:
            if x or y:
                raise ValueError("The coordinate instructions are inconsistent.")

    expressions = {}

    def get_expression(target_index):
        if target_index in expressions:
            return expressions[target_index]

        pending = [target_index]
        needed = set()
        while pending:
            index = pending.pop()
            if index in needed or index not in basis:
                continue
            needed.add(index)
            row, _ = basis[index]
            pending.extend(
                dependency
                for dependency in row
                if dependency != index and dependency in basis
            )

        for index in sorted(needed, reverse=True):
            row, (x, y) = basis[index]
            free_coefficients = {}
            for dependency, coefficient in row.items():
                if dependency == index:
                    continue
                scale = -coefficient
                if dependency in basis:
                    dependency_x, dependency_y, dependency_free = expressions[
                        dependency
                    ]
                    x += scale * dependency_x
                    y += scale * dependency_y
                    for free_index, free_coefficient in dependency_free.items():
                        updated = (
                            free_coefficients.get(free_index, Fraction(0))
                            + scale * free_coefficient
                        )
                        if updated:
                            free_coefficients[free_index] = updated
                        else:
                            free_coefficients.pop(free_index, None)
                elif scale:
                    free_coefficients[dependency] = scale
            expressions[index] = (x, y, free_coefficients)

        if target_index not in expressions:
            expressions[target_index] = (
                Fraction(0),
                Fraction(0),
                {target_index: Fraction(1)},
            )
        return expressions[target_index]

    positions = {}
    for target in targets:
        if target not in indexes:
            continue
        x, y, free_coefficients = get_expression(indexes[target])
        if free_coefficients:
            continue
        if x.denominator != 1 or y.denominator != 1:
            raise ValueError(
                f"The resolved coordinates for {target} are not integers."
            )
        positions[target] = (int(x), int(y))

    return positions


def main():
    parser = argparse.ArgumentParser(
        description="Organize light coordinates from an instruction file."
    )
    parser.add_argument("filename", help="Coordinate instruction file")
    parser.add_argument("targets", nargs="*", help="Locations to solve for")
    parser.add_argument(
        "--list",
        action="store_true",
        help="Print all parsed coordinate instructions",
    )
    args = parser.parse_args()

    exact, relative, vague = ProcessInputfile(args.filename)
    if args.list:
        PrintCoordinates(exact, relative, vague)
        PrintSummary(exact, relative, vague)

    targets = [target.upper() for target in args.targets]
    if not targets:
        named_locations = {
            name for name, _, _ in exact
        } | {
            location
            for name, _, _, reference in relative
            for location in (name, reference)
        } | {
            location
            for name, first, second in vague
            for location in (name, first, second)
        }
        targets = [
            target for target in DEFAULT_TARGETS if target in named_locations
        ]
        if not targets:
            raise ValueError(
                "Input does not contain either default target: "
                + " or ".join(DEFAULT_TARGETS)
            )

    positions = ResolveCoordinates(exact, relative, vague, targets)
    for target in targets:
        if target not in positions:
            raise ValueError(f"Could not resolve the coordinates of {target}.")
        print(f"[{target}] {positions[target][0]},{positions[target][1]}")

if __name__ == "__main__":
    main()
