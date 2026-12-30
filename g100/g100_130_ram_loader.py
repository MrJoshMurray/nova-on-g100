#!/usr/bin/env python3
"""DC-G100 build 1.30 (0x0130): temporary RAM loader for NOVA. TEST VERSION.

Not yet run on a 1.30 camera: its addresses and checksums come from the 1.30
firmware file. Run --status first.

  (no option)  explain the plan; sends nothing
  --install    check the camera, write the loader to RAM, verify, then hook it
  --status     read only: is it installed, and has it run?

The loader runs each time the camera works out the card's size and free
space, which is more than once per start. It makes the original call, then
looks for A:\\G100DL30.BIN. With no such file it returns to the camera. A
program it starts must stop it running again; NOVA does (see
docs/FINDINGS.md). Removing the battery removes the loader. Nothing here
writes to flash. Addresses and data are fixed below; no write is ever retried.
"""
import argparse
import hashlib
import os
import struct
import sys
import time

sys.path.insert(0, os.path.expanduser("~/github/lumix-gx8-usb-service/tools"))
import lumix_service_read as svc  # noqa: E402  (the read tool already used)

GAP_BLOCK, GAP = 0x05290000, 0x05290140
PATH, STATE = GAP + 0x64, GAP + 0x7C
HOOK_BLOCK, HOOK = 0x04C6CC00, 0x04C6CE7E
HOOK_OLD, HOOK_NEW = bytes.fromhex("fff7edf9"), bytes.fromhex("23f25ff1")
LOAD_BLOCK = 0x05385000

STUB = bytes.fromhex("70b5dcf58bf0124c206801302060114d4ff4d62628463146a9f4d4e8a4f11800294632463cf65ff7606008280edb28463146a9f4c8e82868a0600749884205d1a9f4d4e92068691d8847e06070bd00bfbc0129050050380547313030")
# NOVA replaces the first word of the stub with a branch while it is running.
NOVA_WORD = bytes.fromhex("f4f09ebf")
PATH_BYTES = b"A:\\G100DL30.BIN\0"
STATE_INIT = struct.pack("<4I", 0, 0xDEAD0000, 0, 0)
assert (len(STUB), len(PATH_BYTES), len(STATE_INIT)) == (92, 16, 16)

# SHA-256 of 1 KB blocks from the 1.30 firmware file. In the hook block the hook is
# set to its original bytes, and in the gap block the 148-byte gap to FF.
KNOWN = {
    0x04C6C000: "e321e2a78c287168fd11227e7bc83c9231e54547eff2a84c5dc943b897ef2410",
    0x04C6CC00: "6ef55e5313978fbf72d3dac1e7e2e287ef44aaa816415b1ed595b463cfb60c14",
    0x04CCD000: "3e814a070fcd6f9a8a2756853dd0ac067ec42c96b173230a0e0b20942515b415",
    0x04F39000: "d4af8cbf16922f644f3c6bde316b631049caa580dd114f630c0f8c34824df2ee",
    0x04F39400: "6165dc3e5b34160e385052bb7d28b94fd8888ba27a6f92a0d0770c5f637c4b87",
    0x05290000: "0ee737adb90e5365f57731bc0a248b632f4998c3ac8818662c9e7e6c1554f815",
}

PLAN = [
    (base + i, blob[i:i + 2])
    for base, blob in ((GAP, STUB), (PATH, PATH_BYTES), (STATE, STATE_INIT))
    for i in range(0, len(blob), 2)
]
HOOK_PLAN = [(HOOK, HOOK_NEW[:2]), (HOOK + 2, HOOK_NEW[2:])]
ALLOWED = dict(PLAN + HOOK_PLAN)
assert len(PLAN) == 62 and len(ALLOWED) == 64


class Stop(Exception):
    pass


def read_block(dev, addr):
    frame = svc.build_block_read(addr)
    reply, error = b"", None
    try:
        reply = svc.exchange(dev, frame)
        problems = svc.validate_block_reply(reply)
        if problems:
            error = "; ".join(problems)
    except Exception as exc:
        reply, error = getattr(exc, "received", b""), str(exc)
    svc.save_block_evidence(addr, frame, reply, error)
    if error:
        raise Stop(f"Read at 0x{addr:08X} failed: {error}.")
    time.sleep(0.2)
    return reply[4:1028]


def write_two(dev, addr, data):
    """Send one two-byte write from the fixed plan, once."""
    if ALLOWED.get(addr) != data:
        raise Stop(f"0x{addr:08X} is not in the fixed plan.")
    frame = bytearray(16)
    frame[0:4] = b"\x08\x00\xff\x9c"
    frame[4:8] = addr.to_bytes(4, "little")
    frame[8:10] = data
    frame[14] = svc.frame_checksum(frame)
    t = svc.TIMEOUT_MS
    try:
        dev.ctrl_transfer(0x40, 0, 0, 0, None, timeout=t)
        if dev.write(svc.EP_OUT, bytes(frame), timeout=t) != 16:
            raise RuntimeError("frame only partly sent")
        time.sleep(svc.SETTLE_S)
        dev.ctrl_transfer(0x40, 0, 0, 1, None, timeout=t)
        kind = bytes(dev.read(svc.EP_IN, 1, timeout=t))
        if kind != b"\x08":
            raise RuntimeError(f"unexpected reply type {kind.hex() or 'empty'}")
        dev.ctrl_transfer(0x40, 0, 0, 1, None, timeout=t)
        reply = bytes(dev.read(svc.EP_IN, 16, timeout=t))
        if reply[:4] != b"\x08\x00\xff\x01":
            raise RuntimeError(f"unexpected reply {reply.hex(' ')}")
    except Exception as exc:
        raise Stop(f"Write at 0x{addr:08X} was not confirmed: {exc}.")
    time.sleep(0.05)


def cut(block, base, addr, size):
    i = addr - base
    return block[i:i + size]


def same_as_known(block, base, addr=None, original=b""):
    if addr is not None:
        i = addr - base
        block = block[:i] + original + block[i + len(original):]
    return hashlib.sha256(block).hexdigest() == KNOWN[base]


def inspect(dev):
    """Check the build and all code the loader calls. Return (hook, gap bytes)."""
    if read_block(dev, 0x04B60000)[:2] != b"\x30\x01":
        raise Stop("This is not build 1.30.")
    for base in (0x04C6C000, 0x04CCD000, 0x04F39000, 0x04F39400):
        if not same_as_known(read_block(dev, base), base):
            raise Stop(f"Camera code at 0x{base:08X} is not as expected.")
    block = read_block(dev, HOOK_BLOCK)
    if not same_as_known(block, HOOK_BLOCK, HOOK, HOOK_OLD):
        raise Stop("Code around the SD card hook is not as expected.")
    hook = cut(block, HOOK_BLOCK, HOOK, 4)
    block = read_block(dev, GAP_BLOCK)
    if not same_as_known(block, GAP_BLOCK, GAP, b"\xff" * 148):
        raise Stop("Memory around the gap is not as expected.")
    return hook, cut(block, GAP_BLOCK, GAP, 148)


def report(gap):
    in_use = gap[:4] == NOVA_WORD
    if (not in_use and gap[:4] != STUB[:4]) or gap[4:92] != STUB[4:] or gap[0x64:0x74] != PATH_BYTES:
        raise Stop("The hook is set but the loader is damaged. Remove the battery.")
    calls, result, marker, ret = struct.unpack("<4I", gap[0x7C:0x8C])
    print(f"Runs: {calls}   file result: 0x{result:08X}   "
          f"marker: 0x{marker:08X}   app result: 0x{ret:08X}")
    if calls == 0:
        print("RESULT: INSTALLED, NOT RUN YET.")
    elif result == 0xDEAD0000:
        print("RESULT: STARTED BUT DID NOT FINISH LOOKING FOR THE FILE.")
    elif result & 0x80000000:
        print("RESULT: THE LOADER HAS RUN. No app file was opened, and it returned.")
    elif marker == 0x30303147:
        print("RESULT: THE LOADER HAS RUN and found an app file.")
    else:
        print("RESULT: THE LOADER HAS RUN. A file was read but not started.")
    return 0


def do_status(dev):
    hook, gap = inspect(dev)
    print("Camera check: build 1.30, code as expected.")
    if hook == HOOK_NEW:
        return report(gap)
    if hook != HOOK_OLD:
        raise Stop("The hook is only partly written. Remove the battery.")
    if gap == b"\xff" * 148:
        print("RESULT: NOT INSTALLED. The camera's memory is in its original state.")
    else:
        print("RESULT: NOT ACTIVE. The gap has data in it, but the hook is original.")
    return 0


def do_install(dev):
    hook, gap = inspect(dev)
    print("Camera check: build 1.30, code as expected.")
    if hook == HOOK_NEW:
        print("Already installed. Nothing was written.")
        return report(gap)
    if hook != HOOK_OLD:
        raise Stop("The hook is only partly written. Remove the battery.")
    want = bytearray(b"\xff" * 148)
    for addr, data in PLAN:
        want[addr - GAP:addr - GAP + 2] = data
    todo = []
    for i in range(0, 148, 2):
        have, target = gap[i:i + 2], bytes(want[i:i + 2])
        if have == target:
            continue
        if have != b"\xff\xff":
            raise Stop("The gap already has other data in it (perhaps the test "
                       "bytes). Remove the battery for 30 seconds, then try again.")
        todo.append((GAP + i, target))
    if set(read_block(dev, LOAD_BLOCK)) != {0xFF}:
        raise Stop("The start of the loading area is not blank.")
    print(f"Ready: {len(todo)} loader writes, then 2 hook writes. All temporary memory.")
    print("Do not insert or remove the SD card, or press any camera button, while this runs.")
    if input("Type INSTALL to continue, or anything else to stop: ").strip() != "INSTALL":
        print("Stopped. Nothing was written.")
        return 0
    for n, (addr, data) in enumerate(todo, 1):
        write_two(dev, addr, data)
        if n % 10 == 0 or n == len(todo):
            print(f"  loader {n}/{len(todo)}")
    block = read_block(dev, GAP_BLOCK)
    if (cut(block, GAP_BLOCK, GAP, 148) != bytes(want)
            or not same_as_known(block, GAP_BLOCK, GAP, b"\xff" * 148)):
        raise Stop("The loader did not read back correctly. The hook was NOT written. "
                   "Remove the battery.")
    print("Loader read back correctly. Writing the hook.")
    try:
        for addr, data in HOOK_PLAN:
            write_two(dev, addr, data)
        block = read_block(dev, HOOK_BLOCK)
        if (cut(block, HOOK_BLOCK, HOOK, 4) != HOOK_NEW
                or not same_as_known(block, HOOK_BLOCK, HOOK, HOOK_OLD)):
            raise Stop("The hook did not read back correctly.")
    except Stop as exc:
        raise Stop(f"{exc} THE HOOK MAY BE INCOMPLETE. Switch off, unplug USB and "
                   "remove the battery before using the camera.")
    print("RESULT: INSTALLED. Loader and hook both read back correctly.")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="DC-G100 build 1.30 temporary RAM loader")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--install", action="store_true")
    g.add_argument("--status", action="store_true")
    a = p.parse_args(argv)
    if not (a.install or a.status):
        print(f"Plan: 62 two-byte writes at 0x{GAP:08X}, then 2 at 0x{HOOK:08X}.")
        print("Dry run: nothing was sent.")
        return 0
    dev = svc.open_camera()
    try:
        return do_install(dev) if a.install else do_status(dev)
    except Stop as exc:
        print(f"STOPPED: {exc}")
        return 1
    finally:
        svc.usb.util.dispose_resources(dev)


if __name__ == "__main__":
    sys.exit(main())
