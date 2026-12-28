from dataclasses import dataclass
import pygame


@dataclass(frozen=True)
class Field:
    arg_index: int
    kind: str
    shift: int
    width: int
    negate: bool = False


@dataclass(frozen=True)
class InstrTemplate:
    base_bits: int
    expected_args: int
    fields: tuple[Field, ...]


REGISTER_COUNT = 16
RAM = 256
VRAM = 256
ROM = 1024
STACK = 16
ROM_WIDTH = 16

PIXEL_SIZE = 50
SCREEN_WIDTH, SCREEN_HEIGHT = PIXEL_SIZE * 16, PIXEL_SIZE * 16

KEY_MAP = {
    pygame.K_l: 0b00000001,
    pygame.K_k: 0b00000010,
    pygame.K_j: 0b00000100,
    pygame.K_h: 0b00001000,
    pygame.K_s: 0b00010000,
    pygame.K_w: 0b00100000,
    pygame.K_d: 0b01000000,
    pygame.K_a: 0b10000000,
}

INSTRUCTIONS = {
    "NOP": InstrTemplate(
        base_bits=0,
        expected_args=0,
        fields=(),
    ),
    "ADD": InstrTemplate(
        base_bits=0x1 << 12,
        expected_args=3,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
            Field(arg_index=2, kind="REG", shift=0, width=4),
        ),
    ),
    "ADDI": InstrTemplate(
        base_bits=0x2 << 12,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="IMM", shift=0, width=8),
        ),
    ),
    "SUB": InstrTemplate(
        base_bits=0x3 << 12,
        expected_args=3,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
            Field(arg_index=2, kind="REG", shift=0, width=4),
        )
    ),
    "AND": InstrTemplate(
        base_bits=0x4 << 12,
        expected_args=3,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
            Field(arg_index=2, kind="REG", shift=0, width=4),
        ),
    ),
    "NAND": InstrTemplate(
        base_bits=0x5 << 12,
        expected_args=3,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
            Field(arg_index=2, kind="REG", shift=0, width=4),
        ),
    ),
    "OR": InstrTemplate(
        base_bits=0x6 << 12,
        expected_args=3,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
            Field(arg_index=2, kind="REG", shift=0, width=4),
        ),
    ),
    "NOR": InstrTemplate(
        base_bits=0x7 << 12,
        expected_args=3,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
            Field(arg_index=2, kind="REG", shift=0, width=4),
        ),
    ),
    "XOR": InstrTemplate(
        base_bits=0x8 << 12,
        expected_args=3,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
            Field(arg_index=2, kind="REG", shift=0, width=4),
        ),
    ),
    "XNOR": InstrTemplate(
        base_bits=0x9 << 12,
        expected_args=3,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
            Field(arg_index=2, kind="REG", shift=0, width=4),
        ),
    ),
    "SHR": InstrTemplate(
        base_bits=(0xA << 12) | 0x0,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "ROTL": InstrTemplate(
        base_bits=(0xA << 12) | 0x1,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "ROTR": InstrTemplate(
        base_bits=(0xA << 12) | 0x2,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "RCL": InstrTemplate(
        base_bits=(0xA << 12) | 0x3,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "RCR": InstrTemplate(
        base_bits=(0xA << 12) | 0x4,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "SWAPN": InstrTemplate(
        base_bits=(0xA << 12) | 0x5,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "BREV": InstrTemplate(
        base_bits=(0xA << 12) | 0x6,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "LOADI": InstrTemplate(
        base_bits=0xB << 12,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="IMM", shift=0, width=8),
        ),
    ),
    "LOAD": InstrTemplate(
        base_bits=(0xA << 12) | 0x7,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "STORE": InstrTemplate(
        base_bits=(0xA << 12) | 0x8,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "VRAMLOAD": InstrTemplate(
        base_bits=(0xA << 12) | 0x9,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "VRAMSTORE": InstrTemplate(
        base_bits=(0xA << 12) | 0xA,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "HLINE": InstrTemplate(
        base_bits=(0xA << 12) | 0xB,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "VLINE": InstrTemplate(
        base_bits=(0xA << 12) | 0xC,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "FILLBUF": InstrTemplate(
        base_bits=(0x14 << 11) | 0xD,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="REG", shift=4, width=4),
        ),
    ),
    "PUSHBUF": InstrTemplate(
        base_bits=(0x15 << 11) | 0xD,
        expected_args=0,
        fields=(),
    ),
    "CTRLIN": InstrTemplate(
        base_bits=(0xA << 12) | 0x0E,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
        ),
    ),
    "RNGIN": InstrTemplate(
        base_bits=(0xA << 12) | 0x1E,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
        ),
    ),
    "JMP": InstrTemplate(
        base_bits=0xC << 12,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="ADDR", shift=0, width=10),
        ),
    ),
    "BRH": InstrTemplate(
        base_bits=0xD << 12,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="COND", shift=10, width=2),
            Field(arg_index=1, kind="ADDR", shift=0, width=10),
        ),
    ),
    "CALL": InstrTemplate(
        base_bits=0xE << 12,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="ADDR", shift=0, width=10),
        ),
    ),
    "RET": InstrTemplate(
        base_bits=(0xA << 12) | 0xF,
        expected_args=0,
        fields=(),
    ),
    "HALT": InstrTemplate(
        base_bits=0xF << 12,
        expected_args=0,
        fields=(),
    ),
    "MOV": InstrTemplate(
        base_bits=0x1 << 12,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "SUBI": InstrTemplate(
        base_bits=0x2 << 12,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="IMM", shift=0, width=8, negate=True),
        ),
    ),
    "INC": InstrTemplate(
        base_bits=(0x2 << 12) | 0x1,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
        ),
    ),
    "DEC": InstrTemplate(
        base_bits=(0x2 << 12) | 0xFF,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
        ),
    ),
    "NEG": InstrTemplate(
        base_bits=0x3 << 12,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=0, width=4),
        ),
    ),
    "NOT": InstrTemplate(
        base_bits=0x7 << 12,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
        ),
    ),
    "SHL": InstrTemplate(
        base_bits=0x1 << 12,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=8, width=4),
            Field(arg_index=1, kind="REG", shift=4, width=4),
            Field(arg_index=1, kind="REG", shift=0, width=4),
        ),
    ),
    "CMP": InstrTemplate(
        base_bits=0x3 << 12,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=4, width=4),
            Field(arg_index=1, kind="REG", shift=0, width=4),
        ),
    ),
    "TEST": InstrTemplate(
        base_bits=0x4 << 12,
        expected_args=2,
        fields=(
            Field(arg_index=0, kind="REG", shift=4, width=4),
            Field(arg_index=1, kind="REG", shift=0, width=4),
        ),
    ),
    "CLEARBUF": InstrTemplate(
        base_bits=(0x14 << 11) | 0xD,
        expected_args=0,
        fields=(),
    ),
    "JZ": InstrTemplate(
        base_bits=0x34 << 10,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="ADDR", shift=0, width=10),
        ),
    ),
    "JNZ": InstrTemplate(
        base_bits=0x35 << 10,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="ADDR", shift=0, width=10),
        ),
    ),
    "JC": InstrTemplate(
        base_bits=0x36 << 10,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="ADDR", shift=0, width=10),
        ),
    ),
    "JNC": InstrTemplate(
        base_bits=0x37 << 10,
        expected_args=1,
        fields=(
            Field(arg_index=0, kind="ADDR", shift=0, width=10),
        ),
    ),
}

REGISTERS = {f"R{i}": i for i in range(REGISTER_COUNT)}
CONDITIONS = {"Z": 0, "NZ": 1, "C": 2, "NC": 3}
