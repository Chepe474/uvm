#!/usr/bin/env python3


import sys
import argparse
import json

SIZES = {
    12: 6,   # LOAD_CONST
    14: 8,   # READ_MEM
    50: 7,   # WRITE_MEM
    30: 7,   # SGN
}

MNEMONICS = {
    12: "LOAD_CONST",
    14: "READ_MEM",
    50: "WRITE_MEM",
    30: "SGN",
}

def decode_instruction(data, offset):
    if offset >= len(data):
        return None, offset

    first_byte = data[offset]
    opcode = first_byte & 0x3F

    if opcode not in SIZES:
        raise ValueError(
            f"Неизвестный опкод {opcode} по смещению {offset}"
        )

    size = SIZES[opcode]
    if offset + size > len(data):
        raise ValueError("Обрезанная команда в конце файла")

    chunk = data[offset:offset + size]
    value = int.from_bytes(chunk, byteorder="little")

    if opcode == 12:
        a = value & 0x3F
        b = (value >> 6) & 0xFFFFFF
        c = (value >> 30) & 0xFFFF
        if c >= 0x8000:
            c -= 0x10000
        fields = {"A": a, "B": b, "C": c}
    elif opcode == 14:
        a = value & 0x3F
        b = (value >> 6) & 0x1FF
        c = (value >> 15) & 0xFFFFFF
        d = (value >> 39) & 0xFFFFFF
        fields = {"A": a, "B": b, "C": c, "D": d}
    elif opcode in (50, 30):
        a = value & 0x3F
        b = (value >> 6) & 0xFFFFFF
        c = (value >> 30) & 0xFFFFFF
        fields = {"A": a, "B": b, "C": c}
    else:
        raise ValueError(f"Неподдерживаемый опкод: {opcode}")

    return {
        "mnemonic": MNEMONICS[opcode],
        "fields": fields,
        "size": size,
    }, offset + size

def load_program(path):
    with open(path, "rb") as f:
        return f.read()

class VirtualMachine:
    def __init__(self, memory_size=4096):
        self.data = [0] * memory_size
        self.instructions = b""

    def load_instructions(self, binary):
        self.instructions = binary

    def run(self):
        pc = 0
        length = len(self.instructions)
        while pc < length:
            instr, next_pc = decode_instruction(self.instructions, pc)
            if instr is None:
                break
            self.execute(instr)
            pc = next_pc

    def execute(self, instr):
        op = instr["mnemonic"]
        f = instr["fields"]

        if op == "LOAD_CONST":
            addr = f["B"]
            const = f["C"]
            self.data[addr] = const

        elif op == "READ_MEM":
            offset = f["B"]
            base_addr = f["C"]
            result_addr = f["D"]
            base = self.data[base_addr]
            self.data[result_addr] = self.data[base + offset]

        elif op == "WRITE_MEM":
            ptr_addr = f["B"]
            val_addr = f["C"]
            dest = self.data[ptr_addr]
            self.data[dest] = self.data[val_addr]

        elif op == "SGN":
            result_addr = f["B"]
            operand_ptr = f["C"]
            addr = self.data[operand_ptr]
            value = self.data[addr]
            if value > 0:
                self.data[result_addr] = 1
            elif value < 0:
                self.data[result_addr] = -1
            else:
                self.data[result_addr] = 0

        else:
            raise ValueError(f"Неизвестная команда: {op}")

    def dump(self, start, end):
        result = {}
        for addr in range(start, end + 1):
            if 0 <= addr < len(self.data):
                result[str(addr)] = self.data[addr]
        return result

def main():
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ (Вариант 27)"
    )
    parser.add_argument(
        "binary",
        help="Путь к бинарному файлу программы",
    )
    parser.add_argument(
        "dump_file",
        help="Путь к файлу дампа памяти (JSON)",
    )
    parser.add_argument(
        "--range",
        default="0:20",
        help="Диапазон адресов для дампа, например 0:20",
    )
    args = parser.parse_args()

    try:
        start_s, end_s = args.range.split(":")
        start = int(start_s)
        end = int(end_s)
    except ValueError:
        print("Ошибка: неверный формат диапазона. Пример: 0:20", file=sys.stderr)
        return 1

    try:
        binary = load_program(args.binary)
    except FileNotFoundError:
        print(f"Ошибка: файл не найден: {args.binary}", file=sys.stderr)
        return 1

    vm = VirtualMachine()
    vm.load_instructions(binary)

    try:
        vm.run()
    except (ValueError, IndexError) as e:
        print(f"Ошибка выполнения: {e}", file=sys.stderr)
        return 1

    dump = vm.dump(start, end)
    with open(args.dump_file, "w", encoding="utf-8") as f:
        json.dump(dump, f, indent=2, ensure_ascii=False)

    print(f"Программа выполнена.")
    print(f"Дамп памяти [{start}:{end}] сохранён в {args.dump_file}")
    print(json.dumps(dump, indent=2, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    sys.exit(main())