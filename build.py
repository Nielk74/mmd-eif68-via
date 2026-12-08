#!/usr/bin/env python3
"""Build the VIA definition files for the MMD EIF68 (also sold as ELF68).

The MMD EIF68 is a 68-key Alice-layout keyboard. MMD has not published a VIA
definition for it, so this script builds one from the board's physical layout.

Two things in a VIA definition must match your keyboard exactly:

  1. vendorId / productId: the USB IDs of your keyboard.
  2. matrix: how many rows and columns the firmware uses, and which
     (row, col) each key is wired to.

The IDs are placeholders and the matrix is a guess. See README.md for how to
find the real values; then either edit VENDOR_ID, PRODUCT_ID, ROWS, COLS and
MATRIX below, or pass --vid / --pid / --rows / --cols on the command line.

Usage:
    python3 build.py --vid 0x1234 --pid 0x5678
"""

import argparse
import json
import pathlib

NAME = "MMD EIF68"

# --- Things you may need to change ---------------------------------------

VENDOR_ID = "0x0000"   # placeholder: replace with your keyboard's USB VID
PRODUCT_ID = "0x0000"  # placeholder: replace with your keyboard's USB PID

ROWS = 5
COLS = 16

# Key name -> (row, col) in the firmware's matrix.
# THESE ARE GUESSES. Use the probe files (see README.md) to find the real
# positions, then fix this table and run the script again.
MATRIX = {
    # row 0
    "Delete": (0, 0), "Esc": (0, 1), "1": (0, 2), "2": (0, 3), "3": (0, 4),
    "4": (0, 5), "5": (0, 6), "6": (0, 7), "7": (0, 8), "8": (0, 9),
    "9": (0, 10), "0": (0, 11), "-": (0, 12), "=": (0, 13),
    "Backspace": (0, 14),
    # row 1
    "PgUp": (1, 0), "Tab": (1, 1), "Q": (1, 2), "W": (1, 3), "E": (1, 4),
    "R": (1, 5), "T": (1, 6), "Y": (1, 7), "U": (1, 8), "I": (1, 9),
    "O": (1, 10), "P": (1, 11), "[": (1, 12), "]": (1, 13), "\\": (1, 14),
    # row 2
    "PgDn": (2, 0), "Caps": (2, 1), "A": (2, 2), "S": (2, 3), "D": (2, 4),
    "F": (2, 5), "G": (2, 6), "H": (2, 7), "J": (2, 8), "K": (2, 9),
    "L": (2, 10), ";": (2, 11), "'": (2, 12), "Enter": (2, 14),
    # row 3
    "Fn": (3, 0), "LShift": (3, 1), "Z": (3, 2), "X": (3, 3), "C": (3, 4),
    "V": (3, 5), "B": (3, 6), "B (right)": (3, 7), "N": (3, 8), "M": (3, 9),
    ",": (3, 10), ".": (3, 11), "/": (3, 12), "Up": (3, 13),
    "RShift": (3, 14),
    # row 4
    "LCtrl": (4, 1), "LWin": (4, 2), "LAlt": (4, 4), "LSpace": (4, 6),
    "RSpace": (4, 8), "RCtrl": (4, 10), "Left": (4, 13), "Down": (4, 14),
    "Right": (4, 15),
}

# --- Physical layout (keyboard-layout-editor format) ----------------------
# You should not need to touch anything below this line.

ALPHA, MOD, ACCENT = "#cccccc", "#aaaaaa", "#777777"
ANGLE = 7  # degrees each centre block is turned

LAYOUT = [
    # Outer keys, not rotated.
    [{"x": 0.55, "c": MOD}, "Delete", {"x": 0.5, "c": ACCENT}, "Esc",
     {"c": ALPHA}, "1", "2",
     {"x": 9.4}, "-", "=", {"c": MOD, "w": 2}, "Backspace"],
    [{"x": 0.35}, "PgUp", {"x": 0.6, "w": 1.5}, "Tab", {"c": ALPHA}, "Q",
     {"x": 9.7}, "P", "[", "]", {"c": MOD, "w": 1.5}, "\\"],
    [{"x": 0.2}, "PgDn", {"x": 0.55, "w": 1.75}, "Caps", {"c": ALPHA}, "A",
     {"x": 10.05}, ";", "'", {"c": ACCENT, "w": 2.25}, "Enter"],
    [{"c": MOD}, "Fn", {"x": 0.55, "w": 2.25}, "LShift", {"c": ALPHA}, "Z",
     {"x": 9.4}, ".", "/", {"c": MOD}, "Up", {"w": 1.75}, "RShift"],
    [{"x": 1.2, "w": 1.5}, "LCtrl", "LWin",
     {"x": 11.5}, "Left", "Down", "Right"],

    # Left centre block, turned clockwise.
    [{"r": ANGLE, "rx": 5.05, "ry": 1, "y": -1, "c": ALPHA},
     "3", "4", "5", "6"],
    [{"x": -0.45}, "W", "E", "R", "T"],
    [{"x": -0.25}, "S", "D", "F", "G"],
    [{"x": 0.25}, "X", "C", "V", "B"],
    [{"x": 0.5, "c": MOD, "w": 1.5}, "LAlt",
     {"c": ALPHA, "w": 2.25}, "LSpace"],

    # Right centre block, turned anticlockwise.
    [{"r": -ANGLE, "rx": 14.45, "ry": 1, "y": -1, "x": -4},
     "7", "8", "9", "0"],
    [{"x": -4.5}, "Y", "U", "I", "O"],
    [{"x": -4.25}, "H", "J", "K", "L"],
    [{"x": -4.75}, "B (right)", "N", "M", ","],
    [{"x": -4.5, "w": 2.75}, "RSpace", {"c": MOD}, "RCtrl"],
]


def key_names(layout):
    return [k for row in layout for k in row if isinstance(k, str)]


def build_keymap(matrix):
    names = key_names(LAYOUT)
    missing = [n for n in names if n not in matrix]
    extra = [n for n in matrix if n not in names]
    if missing or extra:
        raise SystemExit(f"MATRIX mismatch. Missing: {missing} Unknown: {extra}")
    used = {}
    for name, (r, c) in matrix.items():
        if not (0 <= r < ROWS and 0 <= c < COLS):
            raise SystemExit(f"{name} at {r},{c} is outside the {ROWS}x{COLS} matrix")
        if (r, c) in used:
            raise SystemExit(f"{name} and {used[(r, c)]} both use {r},{c}")
        used[(r, c)] = name
    return [
        [f"{matrix[k][0]},{matrix[k][1]}" if isinstance(k, str) else dict(k)
         for k in row]
        for row in LAYOUT
    ]


def definition(name, vid, pid, rows, cols, keymap):
    return {
        "name": name,
        "vendorId": vid,
        "productId": pid,
        "matrix": {"rows": rows, "cols": cols},
        "layouts": {"keymap": keymap},
    }


def probe_keymap(rows, cols):
    """A plain grid with one key for every (row, col) in the matrix."""
    keymap = []
    for r in range(rows):
        row = []
        for c in range(cols):
            if c == 0:
                row.append({"c": MOD if r % 2 else ALPHA})
            row.append(f"{r},{c}")
        keymap.append(row)
    return keymap


def check_id(value):
    n = int(value, 16)
    if not 0 <= n <= 0xFFFF:
        raise argparse.ArgumentTypeError(f"{value} is not a 16-bit hex ID")
    return f"0x{n:04X}"


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")
    print("wrote", path)


def main():
    global ROWS, COLS
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--vid", type=check_id, default=VENDOR_ID,
                    help="USB vendor ID, e.g. 0x1234")
    ap.add_argument("--pid", type=check_id, default=PRODUCT_ID,
                    help="USB product ID, e.g. 0x5678")
    ap.add_argument("--rows", type=int, default=ROWS)
    ap.add_argument("--cols", type=int, default=COLS)
    ap.add_argument("--out", type=pathlib.Path,
                    default=pathlib.Path(__file__).resolve().parent)
    args = ap.parse_args()
    ROWS, COLS = args.rows, args.cols
    vid, pid = check_id(args.vid), check_id(args.pid)

    write(args.out / "mmd_eif68.json",
          definition(NAME, vid, pid, ROWS, COLS, build_keymap(MATRIX)))

    for cols in (14, 15, 16, 17):
        write(args.out / "probe" / f"probe_6x{cols}.json",
              definition(f"{NAME} probe 6x{cols}", vid, pid, 6, cols,
                         probe_keymap(6, cols)))


if __name__ == "__main__":
    main()
