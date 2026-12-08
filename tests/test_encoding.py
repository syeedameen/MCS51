import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import asm51

def asm(src):
    a = asm51.Assembler()
    ok = a.assemble(src.splitlines())
    return a, ok

def bytes_of(src):
    a, ok = asm(src)
    assert ok, a.errors
    return [a.memory[k] for k in sorted(a.memory)]

CASES = [
    ("MOV A,#55H", "74 55"),
    ("MOV 30H,31H", "85 31 30"),            # source byte first
    ("MOV 30H,#0AAH", "75 30 AA"),
    ("MOV DPTR,#1234H", "90 12 34"),
    ("MOV C,ACC.7", "A2 E7"),
    ("MOV P1.0,C", "92 90"),
    ("SETB 20H.3", "D2 03"),
    ("CLR 2FH.7", "C2 7F"),
    ("SETB TR0", "D2 8C"),
    ("ANL C,/P3.2", "B0 B2"),
    ("SJMP $", "80 FE"),
    ("HERE: JB P1.0,HERE", "20 90 FD"),
    ("DJNZ R7,$", "DF FE"),
    ("CJNE A,#10,$", "B4 0A FD"),
    ("CJNE @R1,#0,$", "B7 00 FD"),
    ("DJNZ 40H,$", "D5 40 FD"),
    ("LJMP 0ABCDH", "02 AB CD"),
    ("ORG 0700H\nAJMP 0712H", "E1 12"),
    ("ORG 0100H\nACALL 0234H", "51 34"),
    ("MOV R3,#-1", "7B FF"),
    ("MOV A,#HIGH 1234H", "74 12"),
    ("MOV A,#LOW(1234H)", "74 34"),
    ("MOV A,#'A'", "74 41"),
    ("MOV A,#1010B", "74 0A"),
    ("MOV A,#0x1F", "74 1F"),
    ("MOV A,#17Q", "74 0F"),
    ("MOV A,#2+3*4", "74 0E"),
    ("MOV A,#(2+3)*4", "74 14"),
    ("MOV A,#10 MOD 3", "74 01"),
    ("MOV A,#1 SHL 4", "74 10"),
    ("PUSH ACC", "C0 E0"),
    ("MOVC A,@A+DPTR", "93"),
    ("MOVX @DPTR,A", "F0"),
    ("JMP @A+DPTR", "73"),
    ("JMP 1234H", "02 12 34"),
    ("CALL 1234H", "12 12 34"),
    ("USING 2\nPUSH AR3", "C0 13"),
    ("DB 'Hi',0DH,0AH,0", "48 69 0D 0A 00"),
    ("DB \"a;b\"", "61 3B 62"),
    ("DW 1234H,5", "12 34 00 05"),
    ("mov a , r5", "ED"),
    ("  sjmp fwd\n  nop\nfwd: ret", "80 01 00 22"),
    ("X EQU Y+1\nY EQU L\nMOV A,#X\nL: NOP", "74 03 00"),   # forward EQU chain
    ("CNT SET 1\nMOV A,#CNT\nCNT SET CNT+1\nMOV A,#CNT", "74 01 74 02"),
    ("FLAG BIT 20H.0\nSETB FLAG", "D2 00"),
    ("BUF DATA 40H\nMOV BUF,A", "F5 40"),
    ("IF 1\nNOP\nELSE\nRET\nENDIF", "00"),
    ("IF 0\nNOP\nELSE\nRET\nENDIF", "22"),
    ("NOP\nEND\nRET", "00"),
    ("ORG 10H\nDS 4\nNOP", "00"),
]
for src, want in CASES:
    got = " ".join(f"{b:02X}" for b in bytes_of(src))
    assert got == want, f"{src!r}: got {got}, want {want}"

# DS reserves space: NOP lands at 14H
a, ok = asm("ORG 10H\nDS 4\nNOP"); assert list(a.memory) == [0x14]

ERRORS = [
    ("SJMP L\nORG 200H\nL: NOP", "relative jump out of range"),
    ("ORG 07F0H\nAJMP 0810H", "outside the current"),
    ("MOV A,#300", "does not fit in 8 bits"),
    ("SETB 30H.1", "not bit-addressable"),
    ("MOV A,UNKNOWN", "undefined symbol"),
    ("MOV @R2,A", "bad indirect"),
    ("MOVX A,R0", "invalid operands"),
    ("FOO A", "unknown instruction"),
    ("L: NOP\nL: NOP", "already defined"),
    ("IF 1\nNOP", "missing ENDIF"),
]
for src, frag in ERRORS:
    a, ok = asm(src)
    assert not ok and any(frag in e for e in a.errors), f"{src!r}: {a.errors}"

# Intel HEX format: checksums and end record
a, ok = asm("ORG 0\n" + "\n".join("NOP" for _ in range(20)) + "\nORG 8000H\nDB 1,2,3")
hx = a.intel_hex().split()
assert hx[-1] == ":00000001FF"
for rec in hx:
    b = bytes.fromhex(rec[1:])
    assert sum(b) & 0xFF == 0, rec
assert hx[0].startswith(":10000000") and hx[1].startswith(":04001000") and hx[2].startswith(":03800000")
print(f"OK: {len(CASES)} encodings, {len(ERRORS)} error cases, HEX records valid")
