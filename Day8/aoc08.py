import argparse
from math import isqrt

PASSWORD_START = 100000000000000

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


def FindExtensionStep(seed_length, index):
    completed_steps = index - seed_length
    step = (isqrt(8 * completed_steps + 1) - 1) // 2 + 1
    previous_length = seed_length + step * (step - 1) // 2
    return step, previous_length


def GetCharacterAt(seed, index):
    while index >= len(seed):
        step, previous_length = FindExtensionStep(len(seed), index)
        appended_index = index - previous_length
        if not 0 <= appended_index < step:
            raise ValueError(f"Could not map position {index + 1} to an extension step.")
        if 2 * step - 1 > previous_length:
            raise ValueError(
                f"Step {step} needs {step} letters starting at position "
                f"{step}, but the string has only {previous_length} letters."
            )
        index = 2 * step - 2 - appended_index
    return seed[index]


def GeneratePassword(seed, password_start, password_length):
    if not seed:
        raise ValueError("Seed must not be empty.")
    if password_start < 1:
        raise ValueError("Password start must be at least 1.")
    if password_length < 1:
        raise ValueError("Password length must be at least 1.")

    characters = list(seed)
    password_end =  password_start + password_length - 1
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

def ReverseGeneratePassword(seed, password_start, password_length):
    start_index = PASSWORD_START + password_start - 1
    return "".join(
        GetCharacterAt(seed, start_index + offset)
        for offset in range(password_length)
    )

def main():
    parser = argparse.ArgumentParser(
        description="Generate the password from the seed and parameters."
    )
    parser.add_argument("filename", help="Input file containing the seed and parameters")
    args = parser.parse_args()

    seed, password_start, password_length = ProcessInputfile(args.filename)
    #password = GeneratePassword(seed, password_start, password_length)
    password = ReverseGeneratePassword(seed, password_start, password_length)
    print(password)


if __name__ == "__main__":
    main()
