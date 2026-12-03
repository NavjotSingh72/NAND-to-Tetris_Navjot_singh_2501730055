#!/usr/bin/env python3
"""
Hack Assembler (assembler.py)
Nand to Tetris - Capstone Project
Personal number K = 55 (Roll No: 2501730055)
Extra feature (K mod 3 == 1):
    For an invalid line, prints a clear message with the original line number
    (e.g., "Line 7: invalid instruction") instead of crashing.

Usage:
    python3 assembler.py <input.asm> [output.hack]
"""

import os
import re
import sys

COMP_TABLE = {
    "0":   "0101010",
    "1":   "0111111",
    "-1":  "0111010",
    "D":   "0001100",
    "A":   "0110000",
    "!D":  "0001101",
    "!A":  "0110001",
    "-D":  "0001111",
    "-A":  "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    "M":   "1110000",
    "!M":  "1110001",
    "-M":  "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101",
}

DEST_TABLE = {
    "":    "000",
    "M":   "001",
    "D":   "010",
    "MD":  "011",
    "A":   "100",
    "AM":  "101",
    "AD":  "110",
    "AMD": "111",
}

JUMP_TABLE = {
    "":    "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111",
}

SYMBOL_RE = re.compile(r"^[A-Za-z_.$:][A-Za-z0-9_.$:]*$")


def create_symbol_table() -> dict[str, int]:
    table = {
        "SP": 0,
        "LCL": 1,
        "ARG": 2,
        "THIS": 3,
        "THAT": 4,
        "SCREEN": 16384,
        "KBD": 24576,
    }
    for i in range(16):
        table[f"R{i}"] = i
    return table


def clean_line(raw_line: str) -> str:
    no_comment = raw_line.split("//", 1)[0]
    return no_comment.strip()


def first_pass(raw_lines: list[str], symbols: dict[str, int]) -> tuple[list[tuple[int, str]], list[str]]:
    """
    First reading:
    - Strip comments and blank lines.
    - Record (LABEL) declarations with their ROM address.
    - Return cleaned instructions as (orig_line_num, text) and any error messages.
    """
    instructions: list[tuple[int, str]] = []
    errors: list[str] = []
    rom_address = 0

    for line_num, raw_line in enumerate(raw_lines, start=1):
        line = clean_line(raw_line)
        if not line:
            continue

        if line.startswith("(") or line.endswith(")"):
            if not (line.startswith("(") and line.endswith(")")):
                errors.append(f"Line {line_num}: invalid instruction")
                continue
            label = line[1:-1].strip()
            if not SYMBOL_RE.match(label):
                errors.append(f"Line {line_num}: invalid instruction")
                continue
            if label not in symbols:
                symbols[label] = rom_address
        else:
            instructions.append((line_num, line))
            rom_address += 1

    return instructions, errors


def parse_a_instruction(operand: str, symbols: dict[str, int], next_var_addr: int) -> tuple[str | None, int]:
    if not operand:
        return None, next_var_addr

    if operand.isdigit():
        value = int(operand)
        if 0 <= value <= 32767:
            return f"0{value:015b}", next_var_addr
        return None, next_var_addr

    if SYMBOL_RE.match(operand):
        if operand not in symbols:
            symbols[operand] = next_var_addr
            next_var_addr += 1
        value = symbols[operand]
        return f"0{value:015b}", next_var_addr

    return None, next_var_addr


def parse_c_instruction(line: str) -> str | None:
    dest = ""
    jump = ""
    comp_part = line

    if "=" in comp_part:
        parts = comp_part.split("=")
        if len(parts) != 2:
            return None
        dest, comp_part = parts[0].strip(), parts[1].strip()
        if not dest:
            return None

    if ";" in comp_part:
        parts = comp_part.split(";")
        if len(parts) != 2:
            return None
        comp_part, jump = parts[0].strip(), parts[1].strip()
        if not jump:
            return None

    comp = comp_part.strip()
    if comp not in COMP_TABLE or dest not in DEST_TABLE or jump not in JUMP_TABLE:
        return None

    return "111" + COMP_TABLE[comp] + DEST_TABLE[dest] + JUMP_TABLE[jump]


def assemble(raw_lines: list[str]) -> tuple[list[str], list[str]]:
    symbols = create_symbol_table()
    instructions, errors = first_pass(raw_lines, symbols)

    machine_code: list[str] = []
    next_var_addr = 16

    for line_num, line in instructions:
        if line.startswith("@"):
            operand = line[1:].strip()
            binary, next_var_addr = parse_a_instruction(operand, symbols, next_var_addr)
            if binary is None:
                errors.append(f"Line {line_num}: invalid instruction")
            else:
                machine_code.append(binary)
        else:
            binary = parse_c_instruction(line)
            if binary is None:
                errors.append(f"Line {line_num}: invalid instruction")
            else:
                machine_code.append(binary)

    return machine_code, errors


def main() -> int:
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Usage: python3 assembler.py <input.asm> [output.hack]")
        return 1

    input_path = sys.argv[1]
    if not os.path.isfile(input_path):
        print(f"Error: file not found: {input_path}")
        return 1

    if len(sys.argv) == 3:
        output_path = sys.argv[2]
    else:
        base, _ = os.path.splitext(input_path)
        output_path = f"{base}.hack"

    with open(input_path, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()

    machine_code, errors = assemble(raw_lines)

    if errors:
        for err in errors:
            print(err)
        return 1

    with open(output_path, "w", encoding="utf-8") as f:
        for code in machine_code:
            f.write(code + "\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
