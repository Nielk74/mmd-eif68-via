# MMD EIF68 VIA definition (unofficial)

An unofficial [VIA](https://usevia.app) definition for the **MMD EIF68**, a
68-key Alice-layout keyboard that is also sold as the **ELF68**. MMD hasn't
published a VIA JSON for this board, so this one was built from the board's
physical layout.

![Layout](layout.png)

> **Before it will work you have to fill in two things:**
>
> 1. **Your keyboard's USB IDs.** The files ship with `0x0000` placeholders,
>    and VIA only uses a definition whose IDs match the connected keyboard.
> 2. **The matrix.** Which row and column each key is wired to on the PCB
>    isn't published. The positions in `mmd_eif68.json` are a best guess. The
>    probe files in `probe/` let you read the real ones off your keyboard.
>
> This definition hasn't been tested on a real EIF68 yet. If you get it
> working, please open an issue or PR with your IDs and matrix so everyone
> else can use them.

## Files

| File | What it is |
| --- | --- |
| `mmd_eif68.json` | The VIA definition for the 68-key layout |
| `probe/probe_6xNN.json` | Grid layouts for finding the matrix (see step 4) |
| `build.py` | Generates all the JSON files (Python 3, no dependencies) |
| `layout.png` | Preview of the layout |

## 1. Find your keyboard's USB IDs

Plug the keyboard in **with the USB cable** and switch it to wired mode. The
2.4 GHz dongle has different IDs, and VIA only works over the cable.

- **Windows:** open Device Manager and expand *Keyboards* (or *Human Interface
  Devices*). Open the MMD keyboard, go to *Details*, then *Hardware Ids*. You'll
  see something like `HID\VID_1A2B&PID_3C4D`, which means VID `0x1A2B` and
  PID `0x3C4D`.
- **macOS:** go to Apple menu → *About This Mac* → *More Info* →
  *System Report* → *USB* and select the keyboard. Note the *Vendor ID* and
  *Product ID*.
- **Linux:** run `lsusb`. The IDs are the `xxxx:yyyy` pair on the keyboard's
  line.

## 2. Put the IDs into the files

Either regenerate everything:

```sh
python3 build.py --vid 0x1A2B --pid 0x3C4D   # use your own IDs
```

or open `mmd_eif68.json` (and any probe file you use) in a text editor and
change these two lines:

```json
"vendorId": "0x1A2B",
"productId": "0x3C4D",
```

## 3. Load it in VIA

1. Open <https://usevia.app> in Chrome or Edge. Firefox and Safari can't talk
   to keyboards.
2. Open **Settings** and turn on **Show Design tab**.
3. Go to **Design**, click **Load Draft Definition**, and pick
   `mmd_eif68.json`.
4. Go to **Configure**, click **Authorize device**, and choose the keyboard.

Check that the keys show the right keycodes: Esc should say `Esc`, Q should
say `Q`, and so on. If they do, you're done.

If the keys look shifted or scrambled, the matrix guess is wrong. Go on to
step 4. **Don't remap anything until the labels look right**, because a change
would land on the wrong key.

## 4. Find the real matrix (only if step 3 looked wrong)

Each probe file shows the firmware's keymap as a plain grid with one tile per
matrix position, so you can read off where each key really is.

1. Put your IDs into the four `probe/probe_6xNN.json` files (step 2).
2. Load `probe_6x14.json`, then `6x15`, `6x16` and `6x17` in turn, as in
   step 3. A newly loaded draft replaces the previous one with the same IDs.
   If VIA still shows the old grid, reload the page and load the file again.
3. Pick the one where **every grid row reads like one row of the keyboard**:
   row 0 holds Delete, Esc, 1, 2… and row 1 holds PgUp, Tab, Q, W…. If each
   row looks shifted a bit further than the one before it, the column count is
   wrong. Try the next file.
   - That file's last number is your column count (`COLS`).
   - The number of grid rows filled with base-layer keys is your row count
     (`ROWS`). Rows after that show your Fn layer.
4. Note each key's position as *(grid row, tile number)*, counting both from
   0. Empty tiles are unused positions.
5. Update `ROWS`, `COLS` and the `MATRIX` table at the top of `build.py`, then
   run step 2's command again.

Don't change keys while a probe is loaded.

Stuck? Open an issue with a screenshot of the probe that looks most like a
keyboard, along with your IDs.

## Notes

- **Lighting:** no lighting menu is included, because nobody knows whether
  MMD's firmware exposes its RGB controls to VIA. Keep using the keyboard's Fn
  shortcuts for lighting.
- **Other layout:** the PCB also supports a second layout, with a split
  Backspace, a split left Shift, and Win/Alt instead of arrows. This file
  covers only the 68-key arrow layout. Layout options can be added once the
  matrix is known.
- Every file passes validation with VIA's own definition reader
  (`@the-via/reader`).
- Unofficial. Not affiliated with or endorsed by MMD.
