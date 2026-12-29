from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROGRAMS_DIR = BASE_DIR / "Programs"

# Default assembly file to assemble & run
ASSEMBLY_FILE = PROGRAMS_DIR / "langtons ant.txt"

# Default assembled binary output file
PROGRAM_FILE = PROGRAMS_DIR / "program.txt"

# Instructions per second
IPS = 60
