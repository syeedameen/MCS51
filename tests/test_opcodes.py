"""Every one of the 255 opcodes must be produced exactly once, with the right length."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import asm51

# Standard 8051 instruction lengths, written row by row from the opcode map
LEN = {}
def row(hi, vals):
    for lo, v in enumerate(vals):
        if v: LEN[hi * 16 + lo] = v
row(0x0,[1,2,3,1,1,2,1,1]+[1]*8); row(0x1,[3,2,3,1,1,2,1,1]+[1]*8)
row(0x2,[3,2,1,1,2,2,1,1]+[1]*8); row(0x3,[3,2,1,1,2,2,1,1]+[1]*8)
for r in (0x4,0x5,0x6): row(r,[2,2,2,3,2,2,1,1]+[1]*8)
row(0x7,[2,2,2,1,2,3,2,2]+[2]*8); row(0x8,[2,2,2,1,1,3,2,2]+[2]*8)
row(0x9,[3,2,2,1,2,2,1,1]+[1]*8); row(0xA,[2,2,2,1,1,0,2,2]+[2]*8)
row(0xB,[2,2,2,1,3,3,3,3]+[3]*8); row(0xC,[2,2,2,1,1,2,1,1]+[1]*8)
row(0xD,[2,2,2,1,1,3,1,1]+[2]*8); row(0xE,[1,2,1,1,1,2,1,1]+[1]*8)
row(0xF,[1,2,1,1,1,2,1,1]+[1]*8)
assert len(LEN) == 255

SAMPLE = {"#8": "#12H", "#16": "#1234H", "dir": "30H", "bit": "20H.1", "/bit": "/20H.1",
          "rel": "$", "a11": "0", "a16": "1234H"}
src, expect = ["ORG 0"], []
for mnem, forms in asm51.INSTR.items():
    if mnem == "CALL":                   # alias of LCALL
        continue
    for pattern, opc in forms:
        if mnem == "JMP" and pattern != ("@A+DPTR",):   # JMP addr = LJMP alias
            continue
        regs = range(8) if "Rn" in pattern else range(2) if "@Ri" in pattern else [None]
        for r in regs:
            ops = []
            for p in pattern:
                if p == "Rn": ops.append(f"R{r}")
                elif p == "@Ri": ops.append(f"@R{r}")
                else: ops.append(SAMPLE.get(p, p))
            if mnem in ("AJMP", "ACALL"):
                for page in range(8):     # AJMP/ACALL have 8 opcodes each (address bits 8-10)
                    src.append(f"ORG {page*0x100 + 0x80}")
                    src.append(f"{mnem} {page*0x100:04X}H")
                continue
            src.append(f"{mnem} {', '.join(ops)}")

a = asm51.Assembler()
assert a.assemble(src), a.errors
# walk the listing: every line with bytes is one instruction
seen = {}
for lineno, addr, data, raw, value in a.listing:
    if data:
        op = data[0]
        assert op not in seen, f"opcode {op:02X} produced twice: '{seen[op]}' and '{raw}'"
        seen[op] = raw
        assert len(data) == LEN[op], f"{raw}: length {len(data)}, expected {LEN[op]}"
missing = sorted(set(LEN) - set(seen))
assert not missing, "missing opcodes: " + " ".join(f"{m:02X}" for m in missing)
print(f"OK: {len(seen)} distinct opcodes, all lengths match the 8051 opcode map")
