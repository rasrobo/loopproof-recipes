#!/usr/bin/env python3
"""Pipe Dream Protocol — the recipe as data.

The instrumental spine of the Ras Robo original "Pipe Dream Protocol"
(126 BPM, A minor), decomposed for the 0700-AAM simulator in six
stages. The song is built from found objects; the recipe keeps the
junk names honest:

  1 bucket   the dented bucket = the kick (PADS, track 0),
             four on the floor
  2 lid      the blue bin lid = closed-hat ticks (PADS, track 2),
             offbeat 8ths
  3 bass     the low pipe = pipe bass on the KEYS (track 13):
             A2 A2 F2 G2, one note per beat
  4 riff     the tuned pipes = the pipe riff on the KEYS (track 11),
             the 16-step figure from the brief:
             steps 1 3 5 7 8 9 11 13 = A4 C5 E5 D5 C5 A4 G4 A4
  5 strip    the bridge move: everything falls away to pipe bass +
             riff alone (the song's bridge, "trash was never trash")
  6 finale   prove it: the full stack returns + scrap accents
             (PADS, track 3) on the bar ends + the second pipe
             harmony (KEYS, track 10) answering the riff in bar 2,
             a diatonic third above

Loop = 2 bars, 32 steps. Outputs spec.json (pattern data per stage)
and links.json (one loadable simulator state link per stage — open a
link, press play). The recipe page on the public recipes site is
generated from spec.json.
"""
import json
import sys
from pathlib import Path

import mido

sys.path.insert(0, "/home/hatch/workspace/aam-sim-mcp/src")
from aam_sim_mcp.codec import state_link  # noqa: E402
from aam_sim_mcp.model import Pattern  # noqa: E402

HERE = Path(__file__).resolve().parent
BPM = 126
STEPS = 32

BUCKET, LID, SCRAP = 0, 2, 3          # PADS (unpitched hits)
BASS, RIFF, HARMONY = 13, 11, 10      # KEYS (pitched)

# The pipe riff — brief §2, 1-based steps -> (0-based step, MIDI)
RIFF_NOTES = [(0, 69), (2, 72), (4, 76), (6, 74), (7, 72),
        (8, 69), (10, 67), (12, 69)]            # A4 C5 E5 D5 C5 A4 G4 A4
# Second pipe harmony — a diatonic third above the riff, bar 2 only
HARM_NOTES = [(s, n) for s, n in
           [(0, 72), (2, 76), (4, 79), (6, 77), (7, 76),
            (8, 72), (10, 71), (12, 72)]]       # C5 E5 G5 F5 E5 C5 B4 C5
# Low pipe bass — one note per beat: A2 A2 F2 G2
BASSLINE = [(0, 45), (4, 45), (8, 41), (12, 43)]

FULL = ("bucket", "lid", "bass", "riff", "strip", "finale")


def build(stage: str) -> Pattern:
    cells, vels = {}, {}

    def put(track, step, notes, vel=110):
        cells[f"{track},{step}"] = list(notes)
        vels[f"{track},{step}"] = [vel] * max(1, len(notes))

    for bar in (0, 16):
        if stage in FULL:  # every stage carries the bucket onward cumulatively, except strip handled below
            pass
        if stage != "strip" and stage in ("bucket", "lid", "bass", "riff", "finale"):
            for s in (0, 4, 8, 12):
                put(BUCKET, bar + s, [], 120 if s == 0 else 116)
        if stage in ("lid", "bass", "riff", "finale"):
            for s in (2, 6, 10, 14):
                put(LID, bar + s, [], 92 if s % 4 == 2 else 84)
        if stage in ("bass", "riff", "strip", "finale"):
            for s, n in BASSLINE:
                put(BASS, bar + s, [n], 115)
        if stage in ("riff", "strip", "finale"):
            for s, n in RIFF_NOTES:
                put(RIFF, bar + s, [n], 112)
        if stage == "finale":
            put(SCRAP, bar + 14, [], 105)
            if bar == 16:
                for s, n in HARM_NOTES:
                    put(HARMONY, bar + s, [n], 100)
    return Pattern(bpm=BPM, steps=STEPS, cells=cells, vels=vels)


STAGES = [
    ("bucket", "Step 1 — the bucket: a dented bucket becomes the kick (pads)"),
    ("lid", "Step 2 — the lid: a blue bin lid ticks the offbeats (pads)"),
    ("bass", "Step 3 — the low pipe: A, A, F, G on the keys"),
    ("riff", "Step 4 — the pipe riff: the tune the pipes were hiding (keys)"),
    ("strip", "Step 5 — the strip: the bridge move, pipes alone"),
    ("finale", "Step 6 — prove it: the full stack, scrap and second pipe"),
]


# ---- recipe MIDI — the notation source for the recipes site ----
# notation.py builds the page's step tabs and lead sheet from this
# file, quantized to the step grid, so the notation is the performed
# loop itself. Channels follow the LoopProof notation layout:
# 0 chords, 1 bass, 2 melody, 3 arp, 9 drums (GM kit numbers) — the
# bucket is the kick, the lid the hat, the scrap a crash accent; the
# riff rides the melody channel, the second pipe the arp channel.
# Gates are editorial, as in the other recipes: pitched notes ring
# legato to the next onset on their layer (the samples ring in the
# loop); drum hits gate at half a step.
TICKS_PER_BEAT = 480
STEP_TICKS = 120            # straight 16ths
CYCLES = 4                  # the loop, stated four times
TRACK_MAP = {BUCKET: (9, 36), LID: (9, 42), SCRAP: (9, 49),
             BASS: (1, None), RIFF: (2, None), HARMONY: (3, None)}
MIDI_NAME = "pipe_dream_v1.mid"


def finale_events():
    """(step, dur_steps, channel, note, vel) for one cycle of the
    finale — the full stack, exactly as build("finale") lays it out."""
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
    for ch, prog in ((1, 32), (2, 0), (3, 0), (9, 0)):
        meta.append(mido.Message("program_change", channel=ch,
                                 program=prog, time=0))
    events = finale_events()
    for chans in ((1, 2, 3), (9,)):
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
    spec = {"title": "Pipe Dream Protocol", "bpm": BPM, "steps": STEPS,
            "key": "A minor",
            "figure": "pipe riff A4 C5 E5 D5 C5 A4 G4 A4; pipe bass A2 A2 F2 G2",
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
    # preserve extra loadable links an earlier pass added by hand
    # (e.g. "riffsolo") — a rewrite must not silently drop one
    links_path = HERE / "links.json"
    if links_path.exists():
        for k, v in json.loads(links_path.read_text()).items():
            links.setdefault(k, v)
    links_path.write_text(json.dumps(links, indent=1))
    print("wrote", write_midi())
    print("wrote spec.json + links.json:", ", ".join(links))


if __name__ == "__main__":
    main()
