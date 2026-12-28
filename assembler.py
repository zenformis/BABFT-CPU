import argparse
from pathlib import Path

from config import ASSEMBLY_FILE, PROGRAM_FILE
from constants import CONDITIONS, INSTRUCTIONS, REGISTERS, ROM


class AssemblerError(Exception):
    def __init__(self, line_num: int, message: str):
        super().__init__(f"Line {line_num}: {message}")


def resolve_number(number, line_num) -> int:
    try:
        if number.startswith("0X"):
            return int(number, 16)
        if number.startswith("0B"):
            return int(number, 2)
        return int(number, 10)
    except ValueError:
        raise AssemblerError(line_num, "Immediate must be a number")


class Assembler:
    def __init__(self):
        self.definitions = {}
        self.labels = {}

    @staticmethod
    def tokenise(source_lines: list[str]) -> list[list]:
        tokens = []
        for line_num, line in enumerate(source_lines, start=1):
            parts = line.split(";")[0].replace(",", " ").split()
            if parts:
                tokens.append([line_num, *parts])
        return tokens

    def first_pass(self, tokens: list[list]) -> list[list]:
        pc = 0
        instructions = []

        for token in tokens:
            line_num = token[0]

            # Definitions
            if token[1].lower() == "define":
                self.parse_definition(token)
                continue

            # Labels
            if token[1].startswith("."):
                label = token[1].upper()
                if label in self.labels:
                    raise AssemblerError(line_num, "Duplicate label")
                self.labels[label] = pc
                token = [line_num, *token[2:]]
                if len(token) == 1:
                    continue

            if pc >= ROM:
                raise AssemblerError(token[0], f"Too many instructions, max {ROM}")

            instructions.append(token)
            pc += 1

        return instructions

    def second_pass(self, instructions: list[list]) -> list[str]:
        machine_code = []

        for token in instructions:
            line_num = token[0]
            mnemonic = token[1].upper()
            operands = token[2:]

            if mnemonic not in INSTRUCTIONS:
                raise AssemblerError(token[0], f"{mnemonic} is not a valid instruction")

            spec = INSTRUCTIONS[mnemonic]
            if len(operands) != spec.expected_args:
                raise AssemblerError(
                    line_num,
                    f"Expected {spec.expected_args} args, got {len(operands)}",
                )

            instruction = spec.base_bits
            for field in spec.fields:
                raw_operand = operands[field.arg_index].upper()
                val = self.resolve_operand(raw_operand, field.kind, line_num)
                max_val = (1 << field.width) - 1

                if not 0 <= val <= max_val:
                    raise AssemblerError(
                        token[0],
                        f"Immediate is wrong width, must be between 0 and {max_val}",
                    )

                if field.negate:
                    val = (-val) % (1 << field.width)

                instruction |= (val << field.shift)

            machine_code.append(f"{instruction:016b}")

        return machine_code

    def parse_definition(self, token: list) -> None:
        line_num = token[0]
        if len(token) != 4:
            raise AssemblerError(token[0], f"Expected 3 args got {len(token) - 1}")

        name = token[2].upper()
        if name[0].isdigit():
            raise AssemblerError(token[0], "Definition cannot start with number")
        if name in self.definitions:
            raise AssemblerError(token[0], "Duplicate definition")
        if any(name in d for d in (INSTRUCTIONS, REGISTERS, CONDITIONS)):
            raise AssemblerError(token[0], "Definition cannot match any keywords")

        self.definitions[name] = resolve_number(token[3], line_num)

    def resolve_operand(self, operand: str, kind: str, line_num: int) -> int:
        if kind == "REG":
            if operand not in REGISTERS:
                raise AssemblerError(line_num, "Register arg must be R0-R15")
            return REGISTERS[operand]

        if kind == "COND":
            if operand not in CONDITIONS:
                raise AssemblerError(line_num, "Condition arg must be Z, NZ, C, NC")
            return CONDITIONS[operand]

        if kind == "IMM":
            if operand in self.definitions:
                return self.definitions[operand]
            operand = resolve_number(operand, line_num)
            return operand

        if kind == "ADDR":
            if operand in self.labels:
                return self.labels[operand]
            operand = resolve_number(operand, line_num)
            return operand

        return 0

    def assemble(self, source_lines: list[str]) -> list[str]:
        tokens = self.tokenise(source_lines)
        instructions = self.first_pass(tokens)
        return self.second_pass(instructions)


def assemble_file(
    input_path: Path = ASSEMBLY_FILE,
    output_path: Path | None = PROGRAM_FILE,
) -> list[str]:
    source_lines = input_path.read_text().splitlines()
    assembler = Assembler()
    binary_lines = assembler.assemble(source_lines)

    if output_path is not None:
        Path(output_path).write_text("\n".join(binary_lines) + "\n")

    return binary_lines


def main():
    parser = argparse.ArgumentParser(
        description="Assemble CPU source into binary lines.",
    )
    parser.add_argument(
        "-i",
        "--input_path",
        type=Path,
        default=ASSEMBLY_FILE,
        help="Input assembly file",
    )
    parser.add_argument(
        "-o",
        "--output_path",
        type=Path,
        default=PROGRAM_FILE,
        help="Output binary program file",
    )
    args = parser.parse_args()

    assemble_file(args.input_path, args.output_path)


if __name__ == "__main__":
    main()
