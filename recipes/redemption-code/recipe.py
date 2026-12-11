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

import mido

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


# ---- recipe MIDI — the notation source for the recipes site ----
# notation.py builds the page's step tabs from this file, quantized
# to the step grid, so the notation is the performed bar itself.
# Channels follow the LoopProof notation layout: 1 bass, 9 drums
# (GM kit numbers) — the four fixed sub-bass tracks all ride the
# bass channel with their written pitches; the skank toms, rim and
# shaker take their GM kit numbers. There is no melody channel: the
# bass is the lead, and its step tab is the sheet music for this
# machine. Gates are editorial, as in the other recipes: bass notes
# ring legato to the next onset (the samples ring in the loop);
# drum hits gate at half a step.
TICKS_PER_BEAT = 480
STEP_TICKS = 120            # straight 16ths
CYCLES = 4                  # the bar, stated four times
TRACK_MAP = {KICK: (9, 36), SNARE: (9, 38), HAT: (9, 42),
             CLAP: (9, 39), MTOM: (9, 47), HTOM: (9, 50),
             RIM: (9, 37), SHAKER: (9, 82),
             BC: (1, None), BEB: (1, None), BF: (1, None),
             BG: (1, None)}
MIDI_NAME = "redemption_code_v1.mid"


def finale_events():
    """(step, dur_steps, channel, note, vel) for one cycle of the
    finale — the whole bar, exactly as build("finale") lays it out."""
    pat = build("finale")
    pitched, events = {}, []
    for key, notes in pat.cells.items():
        track, step = (int(x) for x in key.split(","))
        vels = pat.vels[key]
        ch, drum = TRACK_MAP[track]
        if drum is not None:
            events.append((step, 0.5, 9, drum, vels[0]))
        else:
            for n, v in zip(notes, vels):
                pitched.setdefault(ch, {}).setdefault(
                    step, []).append((n, v))
    for ch, by_step in pitched.items():
        onsets = sorted(by_step)
        for i, s in enumerate(onsets):
            nxt = (onsets[i + 1] if i + 1 < len(onsets)
                   else onsets[0] + STEPS)
            for n, v in by_step[s]:
                events.append((s, nxt - s, ch, n, v))
    return sorted(events)


def write_midi():
    mid = mido.MidiFile(ticks_per_beat=TICKS_PER_BEAT)
    meta = mido.MidiTrack()
    mid.tracks.append(meta)
    meta.append(mido.MetaMessage("set_tempo",
                                 tempo=mido.bpm2tempo(BPM), time=0))
    for ch, prog in ((1, 32), (9, 0)):
        meta.append(mido.Message("program_change", channel=ch,
                                 program=prog, time=0))
    events = finale_events()
    for chans in ((1,), (9,)):
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        msgs = []
        for cyc in range(CYCLES):
            base = cyc * STEPS * STEP_TICKS
            for s, d, ch, n, v in events:
                if ch not in chans:
                    continue
                msgs.append((base + round(s * STEP_TICKS),
                             mido.Message("note_on", channel=ch, note=n,
                                          velocity=v, time=0)))
                msgs.append((base + round((s + d) * STEP_TICKS),
                             mido.Message("note_off", channel=ch, note=n,
                                          velocity=0, time=0)))
        msgs.sort(key=lambda x: x[0])
        last = 0
        for t, m in msgs:
            m.time = t - last
            last = t
            tr.append(m)
        tr.append(mido.MetaMessage("end_of_track", time=0))
    mid.save(str(HERE / MIDI_NAME))
    return MIDI_NAME


def main():
    spec = {"title": "Redemption Code", "bpm": BPM, "steps": STEPS,
            "key": "C minor",
            "figure": "one-drop on step 9; bass C C Eb C F G G "
                      "(steps 1 4 7 9 11 13 15)",
            "stages": []}
    spec.update({"step_ticks": STEP_TICKS, "steps_per_cycle": STEPS,
                 "ticks_per_beat": TICKS_PER_BEAT, "cycles": CYCLES})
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
    print("wrote", write_midi())
    print("wrote spec.json + links.json:", ", ".join(links))


if __name__ == "__main__":
    main()
