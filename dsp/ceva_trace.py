# SPDX-License-Identifier: MIT
"""Read-only packet trace support for the OpenOFDM assembler and simulator.

Use iter_packets for linear listings. Call decode_packet before super()._exec_packet
in a CevaSim subclass for a dynamic trace, including loop tails and repeats.
All PCs are byte addresses. All cell lists are in logical execution order.
"""
from __future__ import annotations

import ceva_asm as asm
from ceva_sim import CevaSim


def packet_slots(cpu, i):
    """Return (length in cells, normalized sub-ops). Fail on incomplete input."""
    words = cpu.words
    if not 0 <= i < len(words):
        raise ValueError("packet index outside code")
    n = asm.packet_word_len(words, i)
    raw = words[i:i + n]
    first = words[i]
    header = first & 0xff00 == 0x3d00
    prefix = first & 0xff00 == 0xf800
    if header:
        if n != 2 + ((first >> 3) & 7) + 2 * (first & 7):
            raise ValueError("truncated packet header or payload")
    else:
        if prefix and n < 4:
            raise ValueError("truncated extended instruction")
        if first & 0x8000 and (n < 2 or (n % 2 == 0 and raw[-2] & 0x4000)):
            raise ValueError("missing parallel slot or extension tail")
        # Mirror the simulator's single-issue paths. A three-cell instruction
        # may consume a tail that looks like a separate scalar operation.
        if n <= 2 or (n == 3 and raw[-1] & 0xf800 == 0x3800) or (prefix and n == 4):
            return n, [raw]
    parts = cpu._unpack_vliw_packet(i, n)
    if not parts:
        raise ValueError("empty packet")
    # The simulator can discard a prefix with no modeled consumer. Preserve
    # that evidence explicitly instead of claiming a complete decode.
    offset = int(header)
    if raw[offset] & 0xff00 == 0xf800 and not any(len(p) >= 4 and p[:2] == raw[offset:offset+2] for p in parts):
        return n, [raw]
    return n, parts


def describe(op, pc, fallback=None):
    """Only accept full-slot matches, with optional secondary decoder."""
    try:
        text, width = asm.decode_one(op, 0, pc)
        text = text.strip().removeprefix("||").strip()
        if width == len(op) and not text.startswith("."):
            return text
    except (IndexError, KeyError, ValueError):
        pass
    if fallback is not None:
        match = fallback(op, pc)
        if match:
            return match
    return ".cells " + " ".join(f"{w:04X}" for w in op)


def decode_packet(cpu, i, pc, fallback=None):
    _, parts = packet_slots(cpu, i)
    return {"pc": pc, "slots": [describe(p, pc, fallback) for p in parts]}


def iter_packets(words, base=0, fallback=None):
    """Iterate static packet records with raw cells. No code execution."""
    cpu = CevaSim(list(words), base_addr=base)
    i = 0
    while i < len(cpu.words):
        pc = base + 2 * i
        try:
            n, parts = packet_slots(cpu, i)
        except ValueError as exc:
            raise ValueError(f"at PC {pc:#x}: {exc}") from exc
        yield {"pc": pc, "cells": cpu.words[i:i+n],
               "slots": [describe(p, pc, fallback) for p in parts]}
        i += n
