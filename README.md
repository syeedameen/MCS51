# asm51 – MCS-51 (8051) assembler in Python 3

Converts 8051 assembly into an Intel HEX file that a programmer or simulator can load.
It is a single file that needs only Python 3, with no extra packages.

## Usage

    python3 asm51.py program.asm              # writes program.hex
    python3 asm51.py program.asm -l           # also writes program.lst (listing + symbol table)
    python3 asm51.py program.asm -o out.hex -l out.lst

Exit code 0 means success. On errors it prints the line number and source line, writes nothing, and exits with code 1.

## What it supports

- All 111 instructions (255 opcodes) of the 8051/8052
- Labels (`LOOP:`), `;` comments, and case-insensitive names
- Numbers: `25`, `0FFH`, `0xFF`, `1010B`, `17Q`, `'A'`, and `$` (current address)
- Operators: `+ - * / MOD SHL SHR AND OR XOR NOT HIGH LOW`, comparisons, brackets, and `byte.bit` (`P1.0`, `ACC.7`, `20H.3`)
- Directives: `ORG`, `EQU`, `SET`, `DATA`, `IDATA`, `XDATA`, `BIT`, `CODE`, `DB`, `DW`, `DS`, `USING`, `IF/ELSE/ENDIF`, `END`, and `CSEG AT`
- Predefined SFR and bit names (`P0–P3`, `ACC`, `B`, `PSW`, `SP`, `DPTR` parts, `TMOD`, `TCON`, `SCON`, `SBUF`, `IE`, `IP`, `T2CON`, `TI`, `RI`, `TR0`, `EA`, `CY`, ...)
- Range checks: SJMP and other relative jumps (−128 to +127), AJMP/ACALL 2 KB pages, 8-bit and 16-bit values, and bit-addressable addresses

## Notes

- `JMP addr` and `CALL addr` assemble as `LJMP`/`LCALL`, which are always 3 bytes. Use `SJMP`/`AJMP`/`ACALL` for the short forms.
- `DW` stores the high byte first, like Keil A51.
- Two passes, with pass 1 repeated until all symbols are stable, so labels and `EQU`s can be used before they are defined.

## Tests

    python3 tests/test_opcodes.py    # all 255 opcodes produced once, lengths match the 8051 opcode map
    python3 tests/test_encoding.py   # 50 hand-checked encodings, 10 error cases, HEX checksums
