; example.asm - 8051 demo: send "HELLO" on the serial port, then blink P1.0
; Crystal 11.0592 MHz, UART 9600 baud using Timer 1 in mode 2

LED      BIT   P1.0
COUNT    DATA  30H
BAUD     EQU   0FDH              ; TH1 reload value for 9600 baud

         ORG   0000H
         LJMP  MAIN              ; reset vector

         ORG   0030H
MAIN:    MOV   SP,#5FH
         MOV   TMOD,#20H         ; timer 1, mode 2 (8-bit auto-reload)
         MOV   TH1,#BAUD
         MOV   SCON,#50H         ; UART mode 1, receiver on
         SETB  TR1

         MOV   DPTR,#MSG
SEND:    CLR   A
         MOVC  A,@A+DPTR         ; read next character from code memory
         JZ    BLINK             ; 0 marks the end of the string
         ACALL PUTC
         INC   DPTR
         SJMP  SEND

BLINK:   CPL   LED
         MOV   COUNT,#10
WAIT:    ACALL DELAY
         DJNZ  COUNT,WAIT
         SJMP  BLINK

PUTC:    MOV   SBUF,A
         JNB   TI,$              ; wait until the byte has been sent
         CLR   TI
         RET

DELAY:   MOV   R6,#200           ; about 50 ms at 11.0592 MHz
D1:      MOV   R7,#115
         DJNZ  R7,$
         DJNZ  R6,D1
         RET

MSG:     DB    "HELLO", 0DH, 0AH, 0

         END
