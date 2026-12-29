; variables
LOADI R1, 0x77  ; head
LOADI R2, 4  ; direction 3=left 4=right 8=up 15=down
LOADI R3, 0  ; tail ram pointer
LOADI R4, 0  ; head ram pointer
LOADI R5, 0x7B  ; apple start pos

; constants
LOADI R11, 0x0F  ; bitmask
LOADI R12, 0xF0  ; bitmask
LOADI R14, 3  ; snake colour
LOADI R13, 4  ; background colour
LOADI R15, 8  ; apple colour

FILLBUF R13
STORE R4, R1
VRAMSTORE R1, R14
VRAMSTORE R5, R15

.loop
PUSHBUF

;check inputs
CTRLIN R5
TEST R5, R12
JZ .move_down  ; if no inputs

SHL R5, R5  ; input left
JNC .input_right
LOADI R2, 3
JMP .move_left

.input_right
SHL R5, R5
JNC .input_up
LOADI R2, 4
AND R5, R1, R11
CMP R11, R5
JZ .end  ; if at right edge
INC R1
JMP .check_collision

.input_up
SHL R5, R5
JNC .input_down
LOADI R2, 8
AND R5, R1, R12
JZ .end  ; if at top edge
SUBI R1, 16
JMP .check_collision

.input_down
LOADI R2, 15
AND R5, R1, R12
CMP R12, R5
JZ .end  ; if at bottom edge
ADDI R1, 16
JMP .check_collision

.move_down
CMP R2, R11  ; check down
JNZ .move_up
AND R5, R1, R12
CMP R12, R5
JZ .end  ; if at bottom edge
ADDI R1, 16
JMP .check_collision

.move_up
CMP R2, R15  ; check up
JNZ .move_right
AND R5, R1, R12
JZ .end  ; if at top edge
SUBI R1, 16
JMP .check_collision

.move_right
CMP R2, R13  ; check right
JNZ .move_left
AND R5, R1, R11
CMP R11, R5
JZ .end  ; if at right edge
INC R1
JMP .check_collision

.move_left
AND R5, R1, R11
JZ .end  ; if at left edge
DEC R1

.check_collision
LOAD R5, R3
VRAMSTORE R5, R13  ; clear tail from vram

VRAMLOAD R6, R1
CMP R6, R13  ; check if touching background
JNZ .check_apple

; if touching background
INC R3
INC R4
STORE R4, R1
VRAMSTORE R1, R14
JMP .loop

.check_apple
CMP R6, R15
JNZ .end  ; if collide with tail

; if touching apple
INC R4
STORE R4, R1
VRAMSTORE R1, R14
VRAMSTORE R5, R14

RNGIN R5
VRAMLOAD R6, R5
CMP R6, R14
JNZ .spawn_apple
LOADI R7, 1

.spawn_apple_loop
INC R5
VRAMLOAD R6, R5
CMP R6, R14
JNZ .spawn_apple
INC R7
JNZ .spawn_apple_loop
HALT

.spawn_apple
VRAMSTORE R5, R15
JMP .loop

.end HALT
