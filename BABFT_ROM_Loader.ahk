#Requires AutoHotkey v2.0
#SingleInstance Force

CoordMode "Mouse", "Screen"
SendMode "Event"
SetDefaultMouseSpeed 1

delay := 260

width := 67
height := 72

bl := {x: 238, y: 1243}
br := {x: 2316, y: 1243}
tl := {x: 771, y: 61}
tr := {x: 1787, y: 61}

page_keys := ["{b}", "{n}", "{m}"]

input_file := "C:\Users\mjanu\OneDrive\Documents\cpu programs\program.txt"

*F3:: {
    Send("{LCtrl up}{Alt up}")
    Reload
}

GridToScreen(r, c) {
    global width, height
    global bl, br, tl, tr

    u := (width > 1) ? (c / (width - 1)) : 0.0
    v := (height > 1) ? ((height - 1 - r) / (height - 1)) : 0.0

    dx1 := tr.x - br.x
    dx2 := bl.x - br.x
    sx  := tl.x - tr.x + br.x - bl.x

    dy1 := tr.y - br.y
    dy2 := bl.y - br.y
    sy  := tl.y - tr.y + br.y - bl.y

    det := dx1 * dy2 - dx2 * dy1
    if Abs(det) > 1e-9 {
        g := (sx * dy2 - dx2 * sy) / det
        h := (dx1 * sy - sx * dy1) / det
    } else {
        g := 0.0
        h := 0.0
    }

    a := tr.x - tl.x + tr.x * g
    b := bl.x - tl.x + bl.x * h
    c := tl.x
    d := tr.y - tl.y + tr.y * g
    e := bl.y - tl.y + bl.y * h
    f := tl.y

    w := g * u + h * v + 1.0
    if Abs(w) < 1e-9
        w := 1e-9
    
    return [
        Round((a * u + b * v + c) / w),
        Round((d * u + e * v + f) / w)
    ]
}

F1:: {
    global input_file, page_keys, delay

    page_index := 1
    addr_r := 0
    addr_c := 0
    istr_r := 33
    istr_c := 0

    Loop Read, input_file {
        if (A_Index >= 1025) {
            Send("{LCtrl up}{Alt up}")
            MsgBox("Error: too many instructions, Max 1024")
            Reload
        }
        if (StrLen(A_LoopReadLine) !== 16) {
            Send("{LCtrl up}{Alt up}")
            MsgBox("Error: line " A_Index " wrong length")
            Reload
        }
        if (A_LoopReadLine ~= "[^01]") {
            Send("{LCtrl up}{Alt up}")
            MsgBox("Error: line " A_Index " wrong format")
            Reload
        }
        
        Send("{LCtrl down}")
        Loop Parse, A_LoopReadLine {
            if (A_LoopField == "1") {
                coords := GridToScreen(istr_r, istr_c + A_index - 1)
                Sleep(delay)
                MouseMove(coords[1] + 1, coords[2])
                Sleep(delay)
                MouseMove(coords[1], coords[2])
                Sleep(delay)
                Click
                sleep(delay)
            }
        }

        Send("{LCtrl up}{Alt down}")
        coords := GridToScreen(addr_r, addr_c)
        Sleep(delay)
        MouseMove(coords[1] + 1, coords[2])
        sleep(delay)
        MouseMove(coords[1], coords[2])
        sleep(delay)
        Click
        sleep(delay)
        Send("{Alt up}")

        if (A_Index < 1024 && Mod(A_Index, 256) == 0) {
            Send(page_keys[page_index])
            page_index += 1
            addr_r := 0
            addr_c := 0
            istr_r := 33
            istr_c := 0
        } else if (Mod(A_Index, 64) == 0) {
            addr_r := 0
            addr_c += 17
            istr_r := 33
            istr_c += 17
        } else if (Mod(A_Index, 32) == 0) {
            addr_r += 7
            istr_r += 38
        } else {
            addr_r += 1
        }
    }
}
