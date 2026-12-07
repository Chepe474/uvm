Ассемблер и интерпретатор УВМ (Вариант №27)

Учебный проект по дисциплине «Конфигурационное управление».  
Практическая работа №3

Общее описание

Ассемблер и интерпретатор учебной виртуальной машины (УВМ).

Поддерживаемые команды:
- `LOAD_CONST` — загрузка константы в память
- `READ_MEM` — чтение из памяти со смещением
- `WRITE_MEM` — запись в память по указателю
- `SGN` — унарная операция знака (sgn)

Структура проекта

uvm/
├── README.md
├──.gitignore
├──src/
│   ├── assembler.py
│   └── interpreter.py
├──programs/
│   ├──test_spec.asm
│   ├──copy_array.asm
│   ├──test_sgn.asm
│   ├──vector_sgn.asm
│   ├──vector_pos.asm
│   └──vector_neg.asm
└──tests/


Язык ассемблера

Формат: `МНЕМОНИКА арг1, арг2, ...`

| Команда | Аргументы | Смысл |
|---------|-----------|--------|
| `LOAD_CONST` | адрес, константа | memory[адрес] = константа |
| `READ_MEM` | смещение, база, результат | memory[результат] = memory[memory[база] + смещение] |
| `WRITE_MEM` | указатель, значение | memory[memory[указатель]] = memory[значение] |
| `SGN` | результат, указатель | memory[результат] = sgn(memory[memory[указатель]]) |

Как запустить

```bash
python src/assembler.py programs/vector_sgn.asm programs/vector_sgn.bin

Примеры (этап 5)
Вектор [5, -3, 0, 12, -9] после sgn → [1, -1, 0, 1, -1].
Три набора данных:
смешанный (vector_sgn.asm)
все положительные (vector_pos.asm)
отрицательные и ноль (vector_neg.asm)

Этапы разработки
feat(asm): parse assembly and build intermediate representation
feat(asm): encode instructions to binary machine code
feat(vm): implement interpreter with memory ops and array copy test
feat(alu): implement SGN instruction and test program
feat(test): element-wise SGN on vectors of length 5, three examples