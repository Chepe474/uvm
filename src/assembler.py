#!/usr/bin/env python3

import sys
import argparse

OPCODES = {
    "LOAD_CONST": 12,
    "READ_MEM": 14,
    "WRITE_MEM": 50,
    "SGN": 30,
}

ARG_COUNTS = {
    "LOAD_CONST": 2,
    "READ_MEM": 3,
    "WRITE_MEM": 2,
    "SGN": 2,
}

FIELD_NAMES = {
    "LOAD_CONST": ["A", "B", "C"],
    "READ_MEM": ["A", "B", "C", "D"],
    "WRITE_MEM": ["A", "B", "C"],
    "SGN": ["A", "B", "C"],
}

def parse_line(line, line_no):
    line = line.strip()
    if not line or line.startswith("#") or line.startswith(";"):
        return None

    parts = line.replace(",", " ").split()
    if not parts:
        return None

    mnemonic = parts[0].upper()
    if mnemonic not in OPCODES:
        raise ValueError(
            f"Строка {line_no}: неизвестная команда '{mnemonic}'"
        )

    expected = ARG_COUNTS[mnemonic]
    args = parts[1:]
    if len(args) != expected:
        raise ValueError(
            f"Строка {line_no}: у {mnemonic} ожидается "
            f"{expected} аргумент(ов), получено {len(args)}"
        )

    try:
        args = [int(a) for a in args]
    except ValueError:
        raise ValueError(
            f"Строка {line_no}: аргументы должны быть целыми числами"
        )

    fields = {"A": OPCODES[mnemonic]}
    names = FIELD_NAMES[mnemonic][1:]
    for name, value in zip(names, args):
        fields[name] = value

    return {
        "mnemonic": mnemonic,
        "fields": fields,
    }

def assemble(source_path):
    program = []
    with open(source_path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            instr = parse_line(line, i)
            if instr is not None:
                program.append(instr)
    return program

def print_ir(program):
    for instr in program:
        fields = instr["fields"]
        parts = [f"{k}={v}" for k, v in fields.items()]
        print(f"{instr['mnemonic']}: {', '.join(parts)}")

def main():
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ (Вариант 27)"
    )
    parser.add_argument(
        "source",
        help="Путь к исходному файлу (.asm)",
    )
    parser.add_argument(
        "output",
        nargs="?",
        default="out.bin",
        help="Путь к двоичному файлу-результату",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Режим тестирования: вывести промежуточное представление",
    )
    args = parser.parse_args()

    try:
        program = assemble(args.source)
    except (FileNotFoundError, ValueError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 1

    if args.test:
        print("=== Промежуточное представление ===")
        print_ir(program)
        print("====================================")
        print(f"Команд: {len(program)}")
    else:
        print(f"Ассемблировано команд: {len(program)}")
        print("(Двоичный вывод будет реализован на этапе 2)")

    return 0

if __name__ == "__main__":
    sys.exit(main())