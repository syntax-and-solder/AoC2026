import argparse
import re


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


def ResolveCoordinates(exact, relative, vague):
    positions = {}

    for name, x, y in exact:
        coordinate = (x, y)
        if name in positions and positions[name] != coordinate:
            raise ValueError(
                f"Conflicting exact coordinates for {name}: "
                f"{positions[name]} and {coordinate}"
            )
        positions[name] = coordinate

    for _ in range(len(exact) + len(relative) + len(vague) + 1):
        changed = False

        for name, dx, dy, reference in relative:
            if reference not in positions:
                continue

            x, y = positions[reference]
            coordinate = (x + dx, y + dy)
            if name not in positions:
                positions[name] = coordinate
                changed = True
            elif positions[name] != coordinate:
                raise ValueError(
                    f"Conflicting coordinates for {name}: "
                    f"{positions[name]} and {coordinate}"
                )

        for name, first, second in vague:
            if first not in positions or second not in positions:
                continue

            first_x, first_y = positions[first]
            second_x, second_y = positions[second]
            sum_x = first_x + second_x
            sum_y = first_y + second_y
            if sum_x % 2 or sum_y % 2:
                raise ValueError(
                    f"{name} is halfway between points with an "
                    "odd coordinate sum."
                )

            coordinate = (sum_x // 2, sum_y // 2)
            if name not in positions:
                positions[name] = coordinate
                changed = True
            elif positions[name] != coordinate:
                raise ValueError(
                    f"Conflicting coordinates for {name}: "
                    f"{positions[name]} and {coordinate}"
                )

        if not changed:
            break

    return positions


def main():
    parser = argparse.ArgumentParser(
        description="Organize light coordinates from an instruction file."
    )
    parser.add_argument("filename", help="Coordinate instruction file")
    parser.add_argument(
        "targets",
        nargs="*",
        default=["SHOVEL", "X"],
        help="Locations to solve for (default: SHOVEL and X)",
    )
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

    positions = ResolveCoordinates(exact, relative, vague)
    for target_name in args.targets:
        target = target_name.upper()
        if target not in positions:
            raise ValueError(f"Could not resolve the coordinates of {target}.")
        print(f"[{target}] {positions[target][0]},{positions[target][1]}")

if __name__ == "__main__":
    main()
