# DC-G100 (original): technical findings

Reference notes for the original Panasonic DC-G100, **build 1.31**, last updated 28-Dec-2026. They replace my earlier posts. Nothing here writes to the camera's flash.

Addresses are runtime addresses unless marked *file*, which means an offset into the `program` partition. Runtime address = `0x04A80000` + file offset. Function addresses are Thumb unless marked ARM.

**Status words**

- **Confirmed:** used successfully on my camera.
- **Matched:** found by disassembly, but not proven on the camera.

## Which build this covers

My camera's menu shows Ver 1.3, but its version word at `0x04B60000` is `31 01`. The downloadable V1.3 file has `30 01`. **"Ver 1.3" therefore covers at least two builds with different addresses.** Check the version word and the actual bytes, not the menu.

| *File* offset in `program` | Shift in build 1.31, compared with the V1.3 file |
|---|---|
| `0x3970BC` | 0 |
| `0x471BB0` to `0x482858` | +0x58 |
| `0x489458` to `0x48C25A` | +0x406 to +0x41C |
| `0x4BA710` | +0x4F0 |
| about `0x67FAC4` | +0x53C |
| `0x77FAC8`, `0x87FAC8` | +0x538 |

Later matching found shifts in both directions, so do not interpolate between these rows.

The G100D's `G100DLDR.BIN` must not be used on a G100. It is linked for `0x05380000` and calls G100D addresses throughout.

## RAM and the service interface

Service mode: hold Fn4 + WB + DISP while switching on, then connect USB.

- RAM can be written with opcode `0x9C`, two bytes at a time, in the same 16-byte frame NOVA uses on the G100D. **Confirmed.**
- RAM survives a power-switch restart if the battery stays in. Taking the battery out clears it. **Confirmed.**

| Area | Address | Use |
|---|---|---|
| Stage-1 gap, 148 bytes | `0x05290678` | RAM loader. **Confirmed** |
| Program area, 428 KB (`0x6B000`) | `0x05385000` to `0x053EFFFF` | NOVA. Still blank after normal use without an app. **Confirmed** |
| Spare area 1 | `0x057E4000` to `0x0582EFFF` | Canister pictures at `0x057E8000`. **Confirmed** |
| Spare area 2 | `0x05EC4000` to `0x05F6EFFF` | Not used. Still blank after photos, video and playback |

The camera's own data runs up to `0x053840DF`, so the G100D load address of `0x05380000` cannot be used.

## Build 1.30 compared with 1.31

Of the addresses the port uses, only these differ. They come from comparing the two firmware files. The loader's check, install and NOVA itself, including touch, have since worked on a 1.30 camera. Every other address the port uses is the same in both.

| Item | 1.31 | 1.30 | Shift |
|---|---|---|---|
| Tap-to-focus function | `0x04E75B60` | `0x04E76078` | +0x518 |
| Touch handler | `0x04E9516C` | `0x04E95684` | +0x518 |
| Tap-to-focus call | `0x04E9565C` | `0x04E95B74` | +0x518 |
| Data cache clean and invalidate | `0x04F397F4` | `0x04F39304` | -0x4F0 |
| Instruction cache invalidate | `0x04F39A1C` | `0x04F3952C` | -0x4F0 |
| Blank gap used by the loader, 148 bytes | `0x05290678` | `0x05290140` | -0x538 |

## Loading a program from the card

The loader is the 92-byte Stage-1 idea from the G100D project, rebuilt for this camera. It hooks one call, then loads `A:\G100DLDR.BIN` to `0x05385000` and calls the code after the 4-byte `G100` marker.

| Item | Address |
|---|---|
| Hook, bytes `FF F7 ED F9` | `0x04C6CE7E` |
| Original target | `0x04C6C25C` |
| `readfile(path, buf, len)` | `0x04CCD026` |

All **confirmed**.

### The hook runs more than once

The hooked call is not a one-off mount event. It is inside a routine at `0x04C6CD7E` that works out the card's size and free space. The loader has no "already running" check, so on each call it rereads the file from the card **over the running program**.

NOVA builds without protection locked up as soon as video recording started. With this protection as the only functional change, video recorded normally, and the count of blocked loader calls rose from 4 to 6 around one clip. The code that makes the call has not been traced.

**Any program started by this loader needs the same protection.** NOVA replaces the loader's first word at `0x05290678` with a branch to its own check. While its task is alive, only the camera's original call runs. After a power-switch restart the task is gone, so the loader runs normally.

### Memory survives the power switch

After a power-switch restart, the program, its variables and its hooks are still in memory, but its task is gone. Hooks can therefore run early in the next start with old values. Check that the task exists before acting on them.

On this camera NOVA's menu flashed up while switching off and again while switching on. Two changes together cured it: opening the menu when Fn1 is released instead of pressed, and dropping an "open" state left from before the restart. What opened the menu during switch-off was not traced.

## Power saving

`0x04DFD536` restarts the camera's Economy timers (display off and sleep). The camera calls it at the end of its key handler and from its touch handler. A program that swallows key presses or touches must call it too, from the same tasks, or the screen goes off while it is being used. The address is the same in 1.30 and 1.31. **Emulator only so far**; the fault itself was seen on a camera.

## Background tasks

| Item | Address | Status |
|---|---|---|
| `cre_tsk(id, const T_CTSK *)`, returns 0 on success | `0x04BBD5BC` | Confirmed |
| `acre_tsk(const T_CTSK *)`: **do not use** | `0x04BBD2D0` | Confirmed |
| ThreadX-style `tx_thread_create` underneath | `0x04B9A9A8` | Matched |
| Task record for ID *n* | `0x06DD4068 + (n - 1) * 0x144` | Confirmed |
| In-use table; the word for ID *n* is 0 when free | `0x06DE6C5C + (n - 1) * 4` | Confirmed |
| Delay in milliseconds | `0x04DB14DC` | Confirmed |
| Interrupt lock / restore | `0x04DB1378` / `0x04DB1384` | Matched |

The packet is six words: attributes, exinf, entry, priority (1 to 511), stack size (at least 200 bytes) and stack pointer. Attribute 2 starts the task at once.

**Use IDs 237, 236 or 235.** The camera creates tasks 1 to 234 by fixed ID, and the table has room for 237. `acre_tsk` returns the lowest free ID, which may belong to a camera task that has not been created yet. The camera's own `cre_tsk` for that ID would then fail with -41. Changing this did not cure the video lock-up, but using a camera-owned ID is still unsafe.

## Files and caches

| Item | Address | Status |
|---|---|---|
| `fs_open` / `fs_close` | `0x04DFB9E0` / `0x04DFBB90` | Confirmed |
| `fs_read` / `fs_write` | `0x04DFBB9E` / `0x04DFBBDC` | Confirmed |
| `fs_seek` | `0x04DFBC18` | Confirmed |
| `fs_get_volume` / `fs_find` / `fs_find_close` | `0x04D6FE1C` / `0x04D6F9C4` / `0x04D6FB3E` | Matched |
| Data-cache clean and invalidate (ARM) | `0x04F397F4` | Confirmed |
| Instruction-cache invalidate (ARM) | `0x04F39A1C` | Confirmed |

`fs_open` mode and access: 2, 0 to read and 1, 1 to write.

## Drawing on the screen

| Item | Value |
|---|---|
| Overlay surface record | `0x08640F08` |
| Width and height (`+0x08`, `+0x0A`) | 1280, 960 |
| Bytes per row (`+0x0C`) | 5120 (the G100D has 4096) |
| Current buffer flag (`+0x0E`) | 0 or 1 |
| Buffer addresses (`+0x10`, `+0x14`) | Clear bit 28 before use |
| Pixel format | 32-bit word `0xRRGGBBAA` |

**Confirmed.** The rear screen shows the top-left 960 x 640. The viewfinder shows the full 1280 x 960. In 16:9 video the picture covers rows 50 to 589 on the rear screen and 120 to 839 in the viewfinder.

### Which display is in use

| Item | Value |
|---|---|
| Display mode word | `0x084753FC` |
| 0 | Rear screen, 960 x 640 |
| 1 | Viewfinder, 1280 x 960 |
| 12 | Viewfinder, 1280 x 480 (from the code only; not seen on the camera) |
| Set by | `0x054D58EA` |
| Width and height in use | `0x0861FA48`, `0x0861FA4C` |

**Confirmed** for modes 0 and 1. The camera passes this value to its display driver on every overlay swap.

Two things that do not work:

- `0x08475F5C` looks like the same flag, but stayed at 0 in the viewfinder.
- The layer record at `0x06A45850` cannot tell them apart. Its first entry covers the rear screen and the viewfinder together.

### Drawing guides over live view

The camera wipes and repaints a whole buffer at a time, so guides must be put back after each repaint. Drawing in both buffers from the swap hook works without flicker. Check a few sample points first and redraw only if they have changed. Write only to transparent pixels, so the camera's icons stay on top. **Confirmed.** The overlay is not recorded in video.

### Holding the buffer swap

The camera redraws its overlay constantly. To stop it drawing over a menu, hook the swap call and, while the menu is open, return 1 with `*idx` set to the current buffer. **Confirmed.**

| Item | G100D (NOVA) | G100 |
|---|---|---|
| Swap call, `r0` = EGL surface, `r1` = pointer to buffer index | `0x054BEB94` | `0x054D5C24` |
| Original target | `0x054F3252` | `0x054EA4EE` |
| Main output manager (rear screen and viewfinder) | `0x08623328` | `0x0861FA30` |
| Second output manager (probably HDMI) | `0x08623360` | `0x0861FA68` |

### Hiding the focus box, level and histogram

These are on separate layers above the menu. **Confirmed** with the focus box.

| Item | Address |
|---|---|
| Hook, bytes `91 F0 A9 F9`, and its target | `0x04C21968`, `0x04CB2CBE` |
| Lock / unlock (ID `0x13`) | `0x04C21824` / `0x04C21DC8` |
| Reapply (output, mask, use cached) | `0x04C2185E` |
| Last mask for each output, bit 7 = output on | `0x06A45850` |

The hook receives a record in `r0`. Words 4, 5 and 6 are layers A, B and C; clear them to hide the layers. It runs with interrupts off, so keep it short.

## Buttons

The call at `0x04C6784A` (bytes `E5 F0 51 FC`) passes each button record to `0x04D4D0F0` in `r0`. It runs only when something changes or repeats, not on every scan as NOVA expects on the G100D. **Confirmed.**

| Record offset | Meaning |
|---|---|
| `+0x00` | Held now |
| `+0x04` | Newly pressed |
| `+0x08` | Repeating while held |
| `+0x0C` | Released |

| Button | Mask |
|---|---|
| Left, right, up, down | `0x1`, `0x2`, `0x4`, `0x8` |
| MENU/SET | `0x10` |
| DISP | `0x40` |
| Q.MENU/Fn2 (delete) | `0x80`, plus `0x1000` in the next group at `+0x10` |
| Shutter half-press | `0x100` |
| Fn1 | `0x80000` |
| Fn4 | `0x400000` |

**If a hook keeps a record from the stock handler, it must return it to the camera's pool.** Call `0x04C7AD52` with `r0 = 6` and `r1 = record`. My first menu did not, and the camera stopped responding to every button, including the power switch, until the battery was taken out.

## Touch

| Item | Address |
|---|---|
| Touch handler, first word `2D E9 F0 47` | `0x04E9516C` |
| Tap-to-focus call, bytes `E0 F7 80 FA`, and its target | `0x04E9565C`, `0x04E75B60` |

**Confirmed.** Replacing the handler's first word covers both of its callers. `r0` points to 16-bit values: x, y, then the event at index 4 (1 down, 2 up, 3 drag). Coordinates are 640 x 480.

## Looks (LUT tables)

The call at `0x04E341AA` (bytes `FF F7 D7 FA`) goes to the loader at `0x04E3375C`, with a section pointer in `r0`. **Confirmed** in live view, JPEGs and video.

| Section offset | Meaning |
|---|---|
| `+0x00` | Picture path. Live view uses 0 and stills use 1, with about 3 calls per photo |
| `+0x04` | Flags (byte) |
| `+0x08` | Look ID, 0 to 77; 7 means the table supplied in this section |
| `+0x0C` | Table: 729 entries of 4 bytes |
| `+0xB70` | 8-byte key; ID 7 is reloaded only when this changes |

- **Entry:** 16-bit Y, then 16-bit `Cb << 6 | Cr`. Each value is 0 to 63, with neutral chroma at 32.
- **Grid:** 9 x 9 x 9 over Y, Cb and Cr, split into eight banks of 125, 100, 100, 80, 100, 80, 80 and 64 entries by odd or even index. NOVA's `lut3d_pack` produces this format.
- **Flags:** stock absolute tables use 7, and the stock identity table uses 5.
- **Stock directory:** `0x052BED20`, 12 bytes per ID. ID 1 is the identity table, 23 to 27 are neutral monochrome, and 28 to 77 are tinted monochrome.
- **Restoring:** values written to the section stay there between frames, so save the original ID and flags and put them back when a look is switched off.

As a check, mid-tones and highlights in a JPEG taken with a stock monochrome table measured Cb -20 and Cr +12, exactly what the table specifies.

## JPEG grain

**Confirmed.** Before developing a JPEG, two builders pass a private 124-byte effect record to one selector. Ask for grain there and the camera does the rest. The record has the same layout as on the G100D.

| Item | Address |
|---|---|
| Calls, bytes `FF F7 D7 FE` and `FF F7 5F FB`, `r0` = record, `r1` = result | `0x04DC3DC0`, `0x04DC44B0` |
| Selector | `0x04DC3B72` |

- Words 3, 6, 8, 13, 18, 20, 22 and 26 switch on the different effects. Leave the record alone if any is already set.
- For grain, set word 22 to 1, word 23 to the strength (1 to 3), and words 24 and 25 to 0. This becomes filter type 9, handled by `imf_mono_grain_effect_filter`.

Measured on a plain bright wall (standard deviation of fine detail in 8-bit brightness): 1 with grain off, then 11, 21 and 32 for strengths 1 to 3. Colour is almost unaffected.

## Live View Composite

The routine at `0x04E122DA` merges one 128-byte block: `r0` = result so far, `r1` = new frame, `r2` = output. It keeps the brighter of each pair of 12-bit RAW values, packed ten to 16 bytes. Its only callers are three worker tasks, each with an 8 KB stack.

| Item | Address |
|---|---|
| Merge routine, first word `F0 B5 00 23` | `0x04E122DA` |
| Calls | `0x04E1253C`, `0x04E126CE`, `0x04E12876` |
| State record | `0x06A46850` |
| Frame counter, 3 = second light frame | `+0x28` |
| Workers finished (mask) | `+0x2C` |
| Stage, 0 = not in use | `+0x30` |

The record layout and the packing match the G100D. Averaging here instead of keeping the brighter value gives LiveND. **Tested in the emulator only.** Two of the calls cross an 8-byte boundary, so it is safer to patch the routine itself than its callers.

## Camera state

| Item | Address | Status |
|---|---|---|
| Clock: hour, minute, second bytes | `0x06A535B0` | Confirmed |
| Battery level, 16-bit: 1 to 5 = 100, 75, 50, 20, 5 % | `0x04AA9216` | Confirmed at level 4. Same address as on the G100D |
| Supply reading and its limit, 16-bit: above the limit = external power | `0x04AA9218`, `0x04B190EC` | From the camera's reader at `0x04CFF8A8` |
| Movie state word, 0 when idle | `0x06AF73C0` | Matched. Same position in its structure as on the G100D |

## Matched, not tried

| Group | Call sites (*file*) | Target (*file*) | Evidence |
|---|---|---|---|
| Shutter decision | `0x1AFCAA`, `0x1B0C36`, `0x1B0FC0` | `0x1AEF18` | All three spacings identical |

Not found yet: shutter count and the video feature addresses (bitrate, recording limit, Open Gate).

## Corrections to my first post

- `program` loads at `0x04A80000`, not `0x04A804F0`. Any address derived from the second value is wrong.
- The main film-mode table written by the setter is at `0x04AB2000`. `0x06D0A540` is a separate state structure.
- The "look applier" at *file* `0x41D412` appears to store four 7-byte custom slots. I have not shown that it applies a look.
- The hook at `0x04C6CE7E` was described as an SD mount hook. It is not; see "The hook runs more than once".
- The grain, SD-loader and USB-handler roles in the first post came from symbol names, not from the code.
