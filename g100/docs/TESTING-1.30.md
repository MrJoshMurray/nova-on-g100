# Testing the build 1.30 version

**This has not run on a 1.30 camera yet.** It was made by comparing the 1.30 and 1.31 firmware files, and it passes in an emulator running the 1.30 code. You would be the first to try it on a camera.

It uses temporary memory only. Nothing is written to flash, and taking the battery out for 30 seconds removes it. You use it at your own risk.

## What you need

- A DC-G100 that reads `30 01` at `0x04B60000`
- A spare SD card with nothing important on it
- A charged battery
- The same computer setup as in the [main instructions](../README.md#install)

The 1.30 files have their own names, so they cannot be confused with the 1.31 ones:

| File | Purpose |
|---|---|
| `g100/g100_130_ram_loader.py` | Loader script for 1.30 only |
| `g100/dist/G100DL30.BIN` | NOVA for 1.30 only. Do not rename it |
| `dist/firmware-v0.913/NOVALUTS.BIN` | Film colours, the same for both |

## Step 1: check only

1. Unplug USB and take the battery out for 30 seconds.
2. Put the battery back. Hold **Fn4 + WB + DISP** while switching on, then plug in USB.
3. From the top of this repository, run:

   ```
   python3 -I g100/g100_130_ram_loader.py --status
   ```

This only reads. It should end with **NOT INSTALLED. The camera's memory is in its original state.** If it says **STOPPED**, please go no further and post the full output in an issue.

## Step 2: install

1. Switch off, unplug USB and take the battery out for 30 seconds.
2. Copy `G100DL30.BIN` and `NOVALUTS.BIN` to the top level of the card.
3. Put the card and battery back. Hold **Fn4 + WB + DISP** while switching on, then plug in USB.
4. Run:

   ```
   python3 -I g100/g100_130_ram_loader.py --install
   ```

5. Check that it ends with **INSTALLED**. If it stops part-way, switch off, unplug USB and take the battery out for 30 seconds.
6. Unplug USB, then switch off and on normally. Wait 15 seconds for "NOVA ready".

## Step 3: things to check

Please go in this order, and stop at the first problem.

1. Does the camera start and take a photo normally?
2. Does Fn1 open NOVA, and do the arrows, SET and touch work?
3. Does **About** show version 1.30?
4. Does a film look appear in live view and in a JPEG?
5. Does a short video record and play back, first with no film loaded and then with one?
6. Does it still work after switching off and on?

LiveND is in the menu but has not been tested on any DC-G100 yet, so leave it until last.

## If something goes wrong

Take the battery out for 30 seconds. To start without NOVA, take the card out too.

When you report a problem, please include what you did, what you saw, the script's output, and the word inside `NOVA.RUN` on the card. Please do not post firmware files or memory dumps.
