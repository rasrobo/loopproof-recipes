#!/usr/bin/env python3
"""Redemption Code — the recipe as data.

The groove layer of Stevenson's "Redemption Code" (HI-FI-AI Sound),
rebuilt as a one-bar loop on the 0700-AAM simulator and taught by the
LoopProof lesson of the same name. 75 BPM, C minor, one bar, 16 steps.
The voice, guitar and horns are the record's own; the heartbeat is
this bar:

  1 drop        the one-drop: kick + rimshot + snare land together
                on step 9 — nothing plays on beat one
  2 bass        the lead: fixed sub-bass tracks, one per note —
                C (steps 1, 4, 9), Eb (7), F (11), G (13, 15)
  3 skank       mid + high toms chop every offbeat (3, 7, 11, 15)
  4 grid        closed hats on the eighths, clap doubling the drop,
                shaker on the quarter notes
  5 subtraction the dub move (TRACK MIX): skank and hats fall away,
                the bar stands on bass and the drop alone
  6 finale      prove it: the whole bar, every layer in

Outputs spec.json (pattern data per stage) and links.json (one
loadable simulator state link per stage — open a link, press play).
The recipe page on the public recipes site is generated from
spec.json.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/home/hatch/workspace/aam-sim-mcp/src")
from aam_sim_mcp.codec import state_link  # noqa: E402
from aam_sim_mcp.model import Pattern  # noqa: E402

HERE = Path(__file__).resolve().parent
BPM = 75
STEPS = 16

KICK, SNARE, HAT, CLAP = 0, 1, 2, 4        # pads (unpitched hits)
MTOM, HTOM, RIM, SHAKER = 6, 7, 8, 9       # pads (unpitched hits)
BC, BEB, BF, BG = 12, 13, 14, 15           # fixed sub-bass (pitched)

# The bass line — 0-based steps -> (track, MIDI): C C Eb C F G G
BASSLINE = [(0, BC, 36), (3, BC, 36), (6, BEB, 39), (8, BC, 36),
            (10, BF, 41), (12, BG, 43), (14, BG, 43)]
SKANK_STEPS = (2, 6, 10, 14)
HAT_STEPS = (0, 2, 4, 6, 8, 10, 12, 14)
SHAKER_STEPS = (0, 4, 8, 12)

FULL = ("drop", "bass", "skank", "grid", "subtraction", "finale")


def build(stage: str) -> Pattern:
    cells, vels = {}, {}

    def put(track, step, notes, vel=110):
        cells[f"{track},{step}"] = list(notes)
        vels[f"{track},{step}"] = [vel] * max(1, len(notes))

    if stage in FULL:  # the one-drop is in every stage
        put(KICK, 8, [], 120)
        put(SNARE, 8, [], 112)
        put(RIM, 8, [], 108)
    if stage in ("bass", "skank", "grid", "subtraction", "finale"):
        for s, t, n in BASSLINE:
            put(t, s, [n], 115)
    if stage in ("skank", "grid", "finale"):
        for s in SKANK_STEPS:
            put(MTOM, s, [], 102)
            put(HTOM, s, [], 102)
    if stage in ("grid", "finale"):
        for s in HAT_STEPS:
            put(HAT, s, [], 90)
    if stage in ("grid", "subtraction", "finale"):
        put(CLAP, 8, [], 106)
        for s in SHAKER_STEPS:
            put(SHAKER, s, [], 94)
    return Pattern(bpm=BPM, steps=STEPS, cells=cells, vels=vels)


STAGES = [
    ("drop", "Step 1 — the one-drop: kick, rim and snare land together on step 9"),
    ("bass", "Step 2 — the bass leads: C, C, Eb, C, F, G, G under the drop"),
    ("skank", "Step 3 — the skank: mid and high toms chop the offbeats"),
    ("grid", "Step 4 — the grid: hats on the eighths, clap on the drop, shaker on the quarters"),
    ("subtraction", "Step 5 — subtraction: the skank and the hats fall away (the TRACK MIX move)"),
    ("finale", "Step 6 — prove it: the whole bar, every layer in"),
]


def main():
    spec = {"title": "Redemption Code", "bpm": BPM, "steps": STEPS,
            "key": "C minor",
            "figure": "one-drop on step 9; bass C C Eb C F G G "
                      "(steps 1 4 7 9 11 13 15)",
            "stages": []}
    links = {}
    for name, label in STAGES:
        pat = build(name)
        spec["stages"].append({"stage": name, "label": label,
                               "pattern": {"bpm": BPM, "steps": STEPS,
                                           "cells": pat.cells,
                                           "vels": pat.vels}})
        links[name] = state_link(pat)
    (HERE / "spec.json").write_text(json.dumps(spec, indent=1))
    (HERE / "links.json").write_text(json.dumps(links, indent=1))
    print("wrote spec.json + links.json:", ", ".join(links))


if __name__ == "__main__":
    main()
