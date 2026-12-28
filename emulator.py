import argparse
from pathlib import Path
import pygame

from config import IPS, PROGRAM_FILE
from constants import (
    KEY_MAP,
    PIXEL_SIZE,
    RAM,
    REGISTER_COUNT,
    ROM,
    ROM_WIDTH,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    STACK,
    VRAM,
)


def de_bruijn_lfsr(x: int) -> int:
    """Advances an 8-bit De Bruijn LFSR state."""
    feedback = (x & 0b00011101).bit_count() ^ int((x >> 1 & 0xFF) == 0) & 1
    return ((feedback << 7) | (x >> 1)) & 0xFF


class CPU:
    def __init__(
        self,
        program_path: Path = PROGRAM_FILE,
        binary_lines: list[str] | None = None,
        ips: int = IPS,
    ):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.vram_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("CPU Emulator")

        self.clock = pygame.time.Clock()
        self.accumulator = 0

        self.running = True
        self.cpu_running = True
        self.inputs = ()
        self.pressed = set()

        self.carry_flag = 0
        self.zero_flag = 0

        self.registers = [0] * REGISTER_COUNT
        self.ram = [0] * RAM
        self.vram = [0] * VRAM
        self.rom = []
        self.pc = 0
        self.stack = [0] * STACK
        self.stack_pointer = 0
        self.controller = 0
        self.rng = 0
        self.ips = ips

        self.OPCODE_HANDLERS = [
            self.nop,
            self.add,
            self.addi,
            self.sub,
            self.and_,
            self.nand,
            self.or_,
            self.nor,
            self.xor,
            self.xnor,
            self.ext,
            self.loadi,
            self.jmp,
            self.brh,
            self.call,
            self.halt,
        ]

        self.SUBOPCODE_HANDLERS = [
            self.shr,
            self.rotl,
            self.rotr,
            self.rcl,
            self.rcr,
            self.swapn,
            self.brev,
            self.load,
            self.store,
            self.vramload,
            self.vramstore,
            self.hline,
            self.vline,
            self.buf,
            self.in_,
            self.ret,
        ]

        self.BUF_HANDLERS = [
            self.fillbuf,
            self.pushbuf,
        ]

        self.IN_HANDLERS = [
            self.ctrlin,
            self.rngin,
        ]

        if binary_lines is None:
            raw_lines = Path(program_path).read_text().splitlines()
        else:
            raw_lines = binary_lines

        for line_num, line in enumerate(raw_lines, start=1):
            line = line.rstrip('\n')
            if line_num > ROM:
                print(f"Error: too many instructions, Max {ROM}")
                self.running = False
                break
            if len(line) != ROM_WIDTH:
                print(f"Error: instruction {line_num} wrong width")
                self.running = False
                break
            if set(line) - {"0", "1"}:
                print(f"Error: instruction {line_num} wrong format")
                self.running = False
                break
            self.rom.append(int(line, 2))

        if len(self.rom) < ROM:
            self.rom.extend([0] * (ROM - len(self.rom)))

    def input(self):
        self.pressed.clear()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                self.pressed.add(event.key)

        self.inputs = pygame.key.get_pressed()

    def cycle(self):
        for key, bitmask in KEY_MAP.items():
            if self.inputs[key]:
                self.controller |= bitmask

        instruction = self.rom[self.pc]
        self.pc = (self.pc + 1) & 0x3FF

        opcode = instruction >> 12 & 0xF
        handler = self.OPCODE_HANDLERS[opcode]
        handler(instruction)

        self.rng = de_bruijn_lfsr(self.rng)

    def read_register(self, address):
        return self.registers[address] & 0xFF

    def write_register(self, address, value):
        if address == 0:
            return
        self.registers[address] = value & 0xFF

    def write_vram(self, address, value):
        self.vram[address] = value & 0xF
        r_bit = (value >> 3) & 0b1
        g_bits = (value >> 1) & 0b11
        b_bit = value & 0b1
        colour = ((r_bit * 255), (g_bits * 85), (b_bit * 255))
        rect = pygame.Rect(
            (address & 0x0F) * PIXEL_SIZE,
            ((address & 0xF0) >> 4) * PIXEL_SIZE,
            PIXEL_SIZE,
            PIXEL_SIZE,
        )
        pygame.draw.rect(self.vram_surface, colour, rect)

    def update_flags(self, result, carry=0):
        self.zero_flag = int(result & 0xFF) == 0
        self.carry_flag = carry

    def decode_2reg_source(self, instruction):
        dest = (instruction >> 8) & 0xF
        source_a = (instruction >> 4) & 0xF
        source_b = instruction & 0xF
        a = self.read_register(source_a)
        b = self.read_register(source_b)
        return dest, a, b

    def decode_1reg_source(self, instruction):
        dest = (instruction >> 8) & 0xF
        source_a = (instruction >> 4) & 0xF
        a = self.read_register(source_a)
        return dest, a

    def nop(self, _instruction):
        pass

    def add(self, instruction):
        dest, a, b = self.decode_2reg_source(instruction)
        result = a + b
        self.write_register(dest, result)
        self.update_flags(result, (result >> 8) & 0x1)

    def addi(self, instruction):
        dest = instruction >> 8 & 0xF
        immediate = instruction & 0xFF
        a = self.read_register(dest)
        result = a + immediate
        self.write_register(dest, result)
        self.update_flags(result, (result >> 8) & 0x1)

    def sub(self, instruction):
        dest, a, b = self.decode_2reg_source(instruction)
        result = (a + ~b) + 1
        self.write_register(dest, result)
        self.update_flags(result, (result >> 8) & 0x1)

    def and_(self, instruction):
        dest, a, b = self.decode_2reg_source(instruction)
        result = a & b
        self.write_register(dest, result)
        self.update_flags(result)

    def nand(self, instruction):
        dest, a, b = self.decode_2reg_source(instruction)
        result = ~(a & b)
        self.write_register(dest, result)
        self.update_flags(result)

    def or_(self, instruction):
        dest, a, b = self.decode_2reg_source(instruction)
        result = a | b
        self.write_register(dest, result)
        self.update_flags(result)

    def nor(self, instruction):
        dest, a, b = self.decode_2reg_source(instruction)
        result = ~(a | b)
        self.write_register(dest, result)
        self.update_flags(result)

    def xor(self, instruction):
        dest, a, b = self.decode_2reg_source(instruction)
        result = a ^ b
        self.write_register(dest, result)
        self.update_flags(result)

    def xnor(self, instruction):
        dest, a, b = self.decode_2reg_source(instruction)
        result = ~(a ^ b)
        self.write_register(dest, result)
        self.update_flags(result)

    def ext(self, instruction):
        subopcode = instruction & 0xF
        handler = self.SUBOPCODE_HANDLERS[subopcode]
        handler(instruction)

    def shr(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        result = a >> 1
        self.write_register(dest, result)
        self.update_flags(result, a & 0x1)

    def rotl(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        result = (a << 1) | (a >> 7)
        self.write_register(dest, result)
        self.update_flags(result, (a >> 7) & 0x1)

    def rotr(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        result = (a >> 1) | (a << 7)
        self.write_register(dest, result)
        self.update_flags(result, a & 0x1)

    def rcl(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        result = (a << 1) | self.carry_flag
        self.write_register(dest, result)
        self.update_flags(result, (a >> 7) & 0x1)

    def rcr(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        result = (a >> 1) | (self.carry_flag << 7)
        self.write_register(dest, result)
        self.update_flags(result, a & 0x1)

    def swapn(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        result = ((a << 4) | (a >> 4))
        self.write_register(dest, result)

    def brev(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        result = 0
        for i in range(8):
            result = (result << 1) | (a & 1)
            a >>= 1
        self.write_register(dest, result)

    def loadi(self, instruction):
        dest = instruction >> 8 & 0xF
        immediate = instruction & 0xFF
        self.write_register(dest, immediate)

    def load(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        result = self.ram[a]
        self.write_register(dest, result)

    def store(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        self.ram[self.read_register(dest)] = a

    def vramload(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        result = self.vram[a]
        self.write_register(dest, result)

    def vramstore(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        self.write_vram(self.read_register(dest), a)

    def hline(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        y = self.read_register(dest) & 0xF0
        for i in range(16):
            self.write_vram(y | i, a)

    def vline(self, instruction):
        dest, a = self.decode_1reg_source(instruction)
        x = self.read_register(dest) & 0x0F
        for i in range(16):
            self.write_vram(x | (i << 4), a)

    def buf(self, instruction):
        subsubopcode = (instruction >> 11) & 0x1
        handler = self.BUF_HANDLERS[subsubopcode]
        handler(instruction)

    def fillbuf(self, instruction):
        a = self.read_register((instruction >> 4) & 0xF)
        for i in range(VRAM):
            self.write_vram(i, a)

    def pushbuf(self, _instruction):
        pygame.Surface.blit(self.screen, self.vram_surface, (0, 0))

    def in_(self, instruction):
        subsubopcode = (instruction >> 4) & 0x1
        handler = self.IN_HANDLERS[subsubopcode]
        handler(instruction)

    def ctrlin(self, instruction):
        dest = (instruction >> 8) & 0xF
        self.write_register(dest, self.controller)
        self.controller = 0

    def rngin(self, instruction):
        dest = (instruction >> 8) & 0xF
        self.write_register(dest, self.rng)

    def jmp(self, instruction):
        address = instruction & 0x3FF
        self.pc = address

    def brh(self, instruction):
        address = instruction & 0x3FF
        condition = (instruction >> 10) & 0x3
        if condition == 0x0 and self.zero_flag:
            self.pc = address
        elif condition == 0x1 and not self.zero_flag:
            self.pc = address
        elif condition == 0x2 and self.carry_flag:
            self.pc = address
        elif condition == 0x3 and not self.carry_flag:
            self.pc = address

    def call(self, instruction):
        address = instruction & 0x3FF
        self.stack[self.stack_pointer] = self.pc
        self.stack_pointer = (self.stack_pointer + 1) & 0xF
        self.pc = address

    def ret(self, _instruction):
        self.stack_pointer = (self.stack_pointer - 1) & 0xF
        self.pc = self.stack[self.stack_pointer]

    def halt(self, _instruction):
        self.cpu_running = False

    def run(self):
        while self.running:
            elapsed_time = self.clock.tick(60) / 1000

            self.input()

            if pygame.K_r in self.pressed:
                self.pc = 0
                self.cpu_running = True
            elif pygame.K_t in self.pressed:
                self.cpu_running = not self.cpu_running

            if self.cpu_running:
                self.accumulator += elapsed_time * self.ips
                cycles = int(self.accumulator)
                self.accumulator -= cycles

                for i in range(cycles):
                    if not self.cpu_running:
                        break
                    self.cycle()

            pygame.display.flip()


def main():
    parser = argparse.ArgumentParser(
        description="Run binary program file",
    )
    parser.add_argument(
        "program_file",
        nargs="?",
        type=Path,
        default=PROGRAM_FILE,
        help="Path to binary program file (defaults to config.PROGRAM_FILE)",
    )
    parser.add_argument(
        "--ips",
        type=int,
        default=IPS,
        help="Instructions per second (defaults to config.IPS)",
    )
    args = parser.parse_args()

    cpu = CPU(program_path=args.program_file, ips=args.ips)
    cpu.run()


if __name__ == '__main__':
    main()
