import argparse
from pathlib import Path

from assembler import AssemblerError, assemble_file
from config import ASSEMBLY_FILE, IPS, PROGRAM_FILE
from emulator import CPU


def main():
    parser = argparse.ArgumentParser(description="Assemble and run a CPU program.")
    parser.add_argument(
        "--i",
        "--assembly_file",
        type=Path,
        default=ASSEMBLY_FILE,
        help="Assembly source file (defaults to config.ASSEMBLY_FILE)",
    )
    parser.add_argument(
        "--o",
        "--program_file",
        nargs="?",
        type=Path,
        default=False,
        const=PROGRAM_FILE,
        help=("Optionally write output to provided file "
              "(defaults to config.PROGRAM_FILE if file is omitted)"),
    )
    parser.add_argument(
        "--ips",
        type=int,
        default=IPS,
        help="Instructions per second (defaults to config.IPS)",
    )
    args = parser.parse_args()

    output_path = PROGRAM_FILE if args.o else None

    try:
        binary_lines = assemble_file(args.i, output_path=output_path)
    except AssemblerError as error:
        print(f"Assembly failed: {error}")
        return

    cpu = CPU(binary_lines=binary_lines, ips=args.ips)
    cpu.run()


if __name__ == "__main__":
    main()
