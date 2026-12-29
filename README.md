# BABFT Computer

A custom 8-bit computer built inside Build A Boat For Treasure using logic gate blocks.
This project contains the assembler and emulator for the computer and a few programs.

## Hardware Specifications

### Processor

- 8-bit CPU
- 16-bit instruction width
- Harvard architecture
- 2-stage fetch/execute pipeline
- Unsigned ALU with carry and zero flags
- 15 × 8-bit general-purpose registers R1-15
- R0 is a zero register

### Memory

- RAM: 256 bytes, 256 × 8-bit, 8-bit address
- VRAM: 128 bytes, 256 × 4-bit, 8-bit address
- ROM: 2 KiB, 1024 × 16-bit, 10-bit address
- Stack: 20 bytes, 16 × 10-bit, 4-bit address

### Special-purpose Registers

- 10-bit program counter
- 16-bit instruction register
- 4-bit stack pointer

### Peripherals

- 16 x 16 pixel, 16 colour, double-buffered display
- 8-bit De Bruijn LFSR random number generator
- 8-button controller

## Instruction Set Architecture

The complete instruction set is documented in this spreadsheet:

[ISA Spreadsheet](https://docs.google.com/spreadsheets/d/e/2PACX-1vSTzuuSuc4p4-iODS4qheJneatMMzJ4AMrag0WdWFAMJR-fUOOxub2XnzcEwpKXnKqE5m1hcEvzqURW/pubhtml)

## Software

This repository contains the following Python files:
- Assembler: Converts assembly files into binary
- Emulator: Emulates the computer using a binary file
- Run: Assembles an assembly file and then run it in the emulator, optionally saving the binary file
- Config: Contains options for default filepaths and IPS
- Constants: Contains Constants used for emulator and assembler, including ISA and memory sizes

### How to run

By default, the programs use the paths and IPS set in config. You can use argparse to override defaults
using "--i" or "--assembly_file" for assembly file, "--o" or "--program_file" for program file, and
"--ips" for IPS. For run specifically if --program_file is omitted it won't save binary,
if --program file is included without a value it will write the binary to the default program file path in config.

### Assembly Language

Assembly programs are written in plain-text .asm files.

- Format for each instruction is exactly as specified in the ISA spreadsheet.
- Each section must be separated by a space, commas are ignored, everything is case-insensitive.
- Anything on a line after a semicolon is ignored, this is used for comments.
- Labels are made by writing a dot and then the label,
labels can be on their own line or before an instruction on the same line.
- Definitions can be made by writing define \[definition] \[number].
Definitions cannot match any register names, instruction names, conditions, labels, and cannot start with a number.
Definitions can only be used for immediates, not addresses. 

### ROM Loading

Binary files are loaded into the computers ROM by first opening the AutoHotkey ROM loader script,
sitting in the ROM chair, pressing v to open the camera, holding screwdriver and then running the script with f1.
It will prompt you to enter the filepath for the binary file and then start loading that into ROM,
it can be stopped any time with f3.
