;init here
; ui init
LOADI R1, 15
LOADI R2, 8
VLINE R2, R1

LOADI R3, 0x34
VRAMSTORE R3, R2
LOADI R3, 0x44
VRAMSTORE R3, R2
LOADI R3, 0x43
VRAMSTORE R3, R2
LOADI R3, 0x53
VRAMSTORE R3, R2

.loop
PUSHBUF

CTRLIN R15
SHR R0, R15
JNC .check_left
; rotate code here

.check_left
SHL R15, R15
JNC .check_right
; move left code here
JMP .update

.check_right
SHL R15, R15
JNC .update
; move right code here

.update
; rest of game logic here
