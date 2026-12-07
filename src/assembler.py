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

SIZES = {
    "LOAD_CONST": 6,
    "READ_MEM": 8,
    "WRITE_MEM": 7,
    "SGN": 7,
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

def encode_instruction(instr):
    mnemonic = instr["mnemonic"]
    f = instr["fields"]
    size = SIZES[mnemonic]

    if mnemonic == "LOAD_CONST":
        a = f["A"] & 0x3F
        b = f["B"] & 0xFFFFFF
        c = f["C"] & 0xFFFF
        value = a | (b << 6) | (c << 30)
    elif mnemonic == "READ_MEM":
        a = f["A"] & 0x3F
        b = f["B"] & 0x1FF
        c = f["C"] & 0xFFFFFF
        d = f["D"] & 0xFFFFFF
        value = a | (b << 6) | (c << 15) | (d << 39)
    elif mnemonic in ("WRITE_MEM", "SGN"):
        a = f["A"] & 0x3F
        b = f["B"] & 0xFFFFFF
        c = f["C"] & 0xFFFFFF
        value = a | (b << 6) | (c << 30)
    else:
        raise ValueError(f"Неизвестная команда для кодирования: {mnemonic}")

    return value.to_bytes(size, byteorder="little")

def encode_program(program):
    result = bytearray()
    for instr in program:
        result.extend(encode_instruction(instr))
    return bytes(result)

def print_ir(program):
    for instr in program:
        fields = instr["fields"]
        parts = [f"{k}={v}" for k, v in fields.items()]
        print(f"{instr['mnemonic']}: {', '.join(parts)}")

def print_bytes(data):
    hex_parts = [f"0x{b:02X}" for b in data]
    print(", ".join(hex_parts))

def main():
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ (Вариант 27)"
    )
    parser.add_argument("source", help="Путь к исходному файлу (.asm)")
    parser.add_argument(
        "output",
        nargs="?",
        default="out.bin",
        help="Путь к двоичному файлу-результату",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Режим тестирования",
    )
    args = parser.parse_args()

    try:
        program = assemble(args.source)
    except (FileNotFoundError, ValueError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 1

    binary = encode_program(program)

    with open(args.output, "wb") as f:
        f.write(binary)

    print(f"Ассемблировано команд: {len(program)}")
    print(f"Записано байт: {len(binary)} -> {args.output}")

    if args.test:
        print("\n=== Промежуточное представление ===")
        print_ir(program)
        print("\n=== Машинный код (байты) ===")
        offset = 0
        for instr in program:
            size = SIZES[instr["mnemonic"]]
            chunk = binary[offset:offset + size]
            print(f"{instr['mnemonic']}: ", end="")
            print_bytes(chunk)
            offset += size
        print("================================")

    return 0

if __name__ == "__main__":
    sys.exit(main())