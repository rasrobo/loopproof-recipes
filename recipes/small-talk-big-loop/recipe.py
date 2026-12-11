#!/usr/bin/env python3
"""Small Talk, Big Loop — the recipe as data.

One four-bar figure, Am–F–C–G (i–VI–III–VII in A minor), 104 BPM,
straight 16ths, built on the 0700-AAM simulator in five stages:

  1 figure   bass roots on 1 & 3 + plucked triad stabs on the "and"
             of 2 and the "and" of 4
  2 pulse    + kick on 1 & 3, closed hats on straight 8ths
  3 melody   + the chorus pluck: root–fifth–octave–fifth, one per beat
  4 bridge   everything strips back to bass + stabs, thinned
             (bass on 1 only, one stab per bar) — then it all returns
  5 finale   the full stack; the hats open to 16ths where the record
             puts the shaker (on this machine the hats take that job — the recipe says
             so out loud)

Outputs spec.json (the pattern data per stage) and links.json (one
loadable simulator state link per stage — open a link, press play).
"""
import json
import sys
from pathlib import Path

import mido

sys.path.insert(0, "/home/hatch/workspace/aam-sim-mcp/src")
from aam_sim_mcp.codec import state_link  # noqa: E402
from aam_sim_mcp.model import Pattern  # noqa: E402

HERE = Path(__file__).resolve().parent
BPM = 104
STEPS = 64

KICK, HAT, BASS, MELODY, STAB = 0, 2, 13, 11, 15

# bar -> (bass root MIDI, stab triad, pluck melody root/fifth/octave/fifth)
BARS = [
    (33, [57, 60, 64], [69, 76, 81, 76]),   # Am: A1 · A3 C4 E4 · A4 E5 A5 E5
    (29, [53, 57, 60], [65, 72, 77, 72]),   # F:  F1 · F3 A3 C4 · F4 C5 F5 C5
    (36, [60, 64, 67], [72, 79, 84, 79]),   # C:  C2 · C4 E4 G4 · C5 G5 C6 G5
    (31, [55, 59, 62], [67, 74, 79, 74]),   # G:  G1 · G3 B3 D4 · G4 D5 G5 D5
]


def build(stage: str) -> Pattern:
    cells, vels = {}, {}

    def put(track, step, notes, vel=110):
        cells[f"{track},{step}"] = list(notes)
        vels[f"{track},{step}"] = [vel] * max(1, len(notes))

    for bar, (root, triad, pluck) in enumerate(BARS):
        b = bar * 16
        # the figure: bass on 1 & 3, stabs on the "and" of 2 & 4
        if stage == "bridge":
            put(BASS, b + 0, [root], 118)
            put(STAB, b + 14, triad, 100)
        else:
            put(BASS, b + 0, [root], 118)
            put(BASS, b + 8, [root], 112)
            put(STAB, b + 6, triad, 100)
            put(STAB, b + 14, triad, 104)
        if stage in ("pulse", "melody", "finale"):
            put(KICK, b + 0, [], 120)
            put(KICK, b + 8, [], 118)
            hat_steps = range(16) if stage == "finale" else range(0, 16, 2)
            for s in hat_steps:
                if b + s > 62:
                    continue  # the sim's step space is 0..62 (63 steps);
                    # a cell on step 63 makes its loader reject the state
                put(HAT, b + s, [], 96 if s % 4 == 0 else 84)
        if stage in ("melody", "finale"):
            for i, n in enumerate(pluck):
                put(MELODY, b + i * 4, [n], 112)
    return Pattern(bpm=BPM, steps=STEPS, cells=cells, vels=vels)


STAGES = [
    ("figure", "Step 1 — the figure: bass roots and chord stabs"),
    ("pulse", "Step 2 — the pulse: kick and hats under the figure"),
    ("melody", "Step 3 — the melody: the chorus pluck on top"),
    ("bridge", "Step 4 — the variation: the bridge strips to bass and stabs"),
    ("finale", "Step 5 — prove it: the full stack, hats open to 16ths"),
]


# ---- recipe MIDI — the notation source for the recipes site ----
# notation.py builds the page's step tabs and lead sheet from this
# file, quantized to the step grid, so the notation is the performed
# loop itself. Channels follow the LoopProof notation layout:
# 0 chords, 1 bass, 2 melody, 3 arp, 9 drums (GM kit numbers).
# Gates are editorial, as in the other recipes: pitched notes ring
# legato to the next onset on their layer (the samples ring in the
# loop); drum hits gate at half a step.
TICKS_PER_BEAT = 480
STEP_TICKS = 120            # straight 16ths
CYCLES = 4                  # the loop, stated four times
TRACK_MAP = {KICK: (9, 36), HAT: (9, 42), BASS: (1, None),
             MELODY: (2, None), STAB: (0, None)}
MIDI_NAME = "small_talk_v1.mid"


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
    for ch, prog in ((0, 0), (1, 32), (2, 0), (9, 0)):
        meta.append(mido.Message("program_change", channel=ch,
                                 program=prog, time=0))
    events = finale_events()
    for chans in ((0, 1, 2), (9,)):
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
    spec = {"title": "Small Talk, Big Loop", "bpm": BPM, "steps": STEPS,
            "key": "A minor", "figure": "Am - F - C - G (i-VI-III-VII)",
            "stages": []}
    spec.update({"step_ticks": STEP_TICKS, "steps_per_cycle": STEPS,
                 "ticks_per_beat": TICKS_PER_BEAT, "cycles": CYCLES})
    links = {}
    for name, label in STAGES:
        p = build(name)
        spec["stages"].append({"stage": name, "label": label,
                               "pattern": p.to_dict()})
        links[name] = state_link(p)
    (HERE / "spec.json").write_text(json.dumps(spec, indent=1))
    (HERE / "links.json").write_text(json.dumps(links, indent=1))
    print("wrote", write_midi())
    for name, url in links.items():
        print(name, url)
    print("wrote spec.json + links.json")


if __name__ == "__main__":
    main()
