import argparse


def ProcessInputfile(filename):
    parameters = {}
    with open(filename, "r", encoding="utf-8") as input_file:
        for line_number, raw_line in enumerate(input_file, start=1):
            line = raw_line.strip()
            if not line:
                continue

            key, separator, value = line.partition(":")
            if not separator:
                raise ValueError(f"Invalid input on line {line_number}: {line}")

            key = key.strip().lower()
            if key in parameters:
                raise ValueError(f"Duplicate parameter on line {line_number}: {key}")
            parameters[key] = value.strip()

    required = {"seed", "password start", "password length"}
    missing = required - parameters.keys()
    if missing:
        raise ValueError(f"Missing input parameter(s): {', '.join(sorted(missing))}")

    try:
        password_start = int(parameters["password start"])
        password_length = int(parameters["password length"])
    except ValueError as error:
        raise ValueError("Password start and length must be integers.") from error

    return parameters["seed"], password_start, password_length


def GeneratePassword(seed, password_start, password_length):
    if not seed:
        raise ValueError("Seed must not be empty.")
    if password_start < 1:
        raise ValueError("Password start must be at least 1.")
    if password_length < 1:
        raise ValueError("Password length must be at least 1.")

    characters = list(seed)
    password_end = password_start + password_length - 1
    step = 1
    while len(characters) < password_end:
        start = step - 1
        end = start + step
        if end > len(characters):
            raise ValueError(
                f"Step {step} needs {step} letters starting at position "
                f"{step}, but the string has only {len(characters)} letters."
            )
        characters.extend(reversed(characters[start:end]))
        step += 1

    return "".join(characters[password_start - 1 : password_end])


def main():
    parser = argparse.ArgumentParser(
        description="Generate the password from the seed and parameters."
    )
    parser.add_argument("filename", help="Input file containing the seed and parameters")
    args = parser.parse_args()

    seed, password_start, password_length = ProcessInputfile(args.filename)
    password = GeneratePassword(seed, password_start, password_length)
    print(password)


if __name__ == "__main__":
    main()
