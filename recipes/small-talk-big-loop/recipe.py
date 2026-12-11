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


def main():
    spec = {"title": "Small Talk, Big Loop", "bpm": BPM, "steps": STEPS,
            "key": "A minor", "figure": "Am - F - C - G (i-VI-III-VII)",
            "stages": []}
    links = {}
    for name, label in STAGES:
        p = build(name)
        spec["stages"].append({"stage": name, "label": label,
                               "pattern": p.to_dict()})
        links[name] = state_link(p)
    (HERE / "spec.json").write_text(json.dumps(spec, indent=1))
    (HERE / "links.json").write_text(json.dumps(links, indent=1))
    for name, url in links.items():
        print(name, url)
    print("wrote spec.json + links.json")


if __name__ == "__main__":
    main()
