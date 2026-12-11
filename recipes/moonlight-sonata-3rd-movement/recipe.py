"""Moonlight Sonata, 3rd movement (Presto agitato) — recipe v1, built
from a VERIFIED score, not from memory.

Source: Mutopia Project, Mutopia-2007/02/11-276, typeset by Stewart
Holmes (CC BY-SA 2.5) — LilyPond engraving after Berners, 1908
(ed. A. Winterberger) of Beethoven Op. 27 No. 2, moonlight3.mid
(LilyPond output at 384 ticks/beat; SHA-256
8b5256217def67f68e0af830e0f7c9a4a71ab6f09e211999a1914c1f39cec082).
Provenance anchor: the same download's moonlight1.mid hashes to the
1st movement's recorded source hash. Cross-checked note-for-note on
bars 1-2 (both staves, ordered pitches per onset — all four
comparisons identical) against KernScores (CCARH, Stanford) Humdrum
**kern sonata14-3.krn (*M4/4, *MM154, key C# minor). Extractor and
full tables: production source/SCORE_NOTES.md + extraction.json.

GRID CORRECTION: the opening figure is SEMIQUAVER arpeggios, not
triplets — Mutopia onsets fall every 96 ticks (a 16th at 384 tpb) and
the KernScores file writes 16th-note tokens throughout. 16 steps per
bar, bars 1-8 = 128 steps. Tempo quarter = 154 (*MM154): one step
lasts 60/154/4 = 0.0974 s; the 8-bar cycle lasts 12.47 s.

Extracted from that file: the continuous rolling arpeggio stream
(each beat rolls one triad upward across an octave-plus, the next
beat starting one chord-tone higher), the crest chords that close
bars 2, 4, 6, 7, 8, and the left hand's eighth-note root/fifth
alternation. Layer split (mechanical, union-verified against the
source): arpeggios = the stream minus crests minus the melody peaks
(80 notes); melody = the rolling top of the stream — a stream onset
higher than the next stream onset, excluding crest steps (23 notes);
chords = the >=3-note crest onsets (36 notes); bass = the left hand
as written (67 notes). Union of the three right-hand layers equals
the source's right-hand stream exactly.

The source MIDI is flat-velocity (all 127), so dynamics are editorial
and documented as such: the storm starts controlled and grows —
arpeggios crescendo bar by bar (62 -> 76), crests climb
(114 -> 126), the melody rides on top (102 -> 116). Pitches and
rhythms are the verified file's; there are NO grid adaptations —
every onset in bars 1-8 sits exactly on the semiquaver grid.

Layering (LoopProof format): drums cycle 0, bass cycle 1, arpeggios
cycle 2, crest chords cycle 3, melody cycle 4, final C# minor
sonority to close. Drums are the LoopProof editorial pulse, as in
the 1st movement — not the score's. Melody rides the flute lead
(GM 73) so it sings over the arpeggios — the RUBRIC separation rule,
because in the score the melody peaks and the figure share one
staff and one hand.

Performance sources (control-source clarity rule): EVERY layer is
played on the PADS; each layer keeps its own keygroup and voice.
See TUTORIAL.md.
"""
import json
import random

import mido

STEP = 60.0 / 154.0 / 4              # one semiquaver at quarter=154
BAR = 16 * STEP
CYCLE_S = 128 * STEP                 # 12.47 s — the 8-bar opening period
BPM = 154.0                          # quarter notes (*MM154)

mid = mido.MidiFile(ticks_per_beat=480)
meta = mido.MidiTrack()
mid.tracks.append(meta)
meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))


def ticks(sec):
    return int(sec * (BPM / 60.0) * 480)


events = []  # (time_ticks, channel, note, dur_ticks, velocity)
expected = []  # melody notes in song seconds, for the output audit
vels = {"drums": {}, "bass": {}, "arp": {}, "chords": {}, "melody": {}}


def add(t, ch, n, dur, vel):
    events.append((ticks(t), ch, n, ticks(dur), max(1, min(127, vel))))


rng = random.Random(27)

# ---- verified excerpt tables (step -> pitches), from the Mutopia file ----
ARP = {1: [44], 2: [49], 3: [52], 5: [49], 6: [52], 7: [56], 9: [52], 10: [56], 11: [61], 13: [56], 14: [61], 15: [64], 17: [61], 18: [64], 19: [68], 21: [64], 22: [68], 23: [73], 25: [68], 26: [73], 33: [44], 34: [48], 35: [51], 37: [48], 38: [51], 39: [56], 41: [51], 42: [56], 43: [60], 45: [56], 46: [60], 47: [63], 49: [60], 50: [63], 51: [68], 53: [63], 54: [68], 55: [72], 57: [68], 58: [72], 65: [49], 66: [53], 67: [56], 69: [53], 70: [56], 71: [61], 73: [56], 74: [61], 75: [65], 77: [61], 78: [65], 79: [68], 81: [65], 82: [68], 83: [73], 85: [68], 86: [73], 87: [77], 89: [73], 90: [77], 97: [49], 98: [54], 99: [57], 100: [61], 101: [61], 102: [66], 103: [69], 104: [73], 105: [73], 106: [78], 113: [49], 114: [52], 115: [55], 116: [61], 117: [61], 118: [64], 119: [67], 120: [73], 121: [73], 122: [76]}
MELODY = {4: [56], 8: [61], 12: [64], 16: [68], 20: [73], 24: [76], 27: [76], 36: [56], 40: [60], 44: [63], 48: [68], 52: [72], 56: [75], 59: [75], 68: [61], 72: [65], 76: [68], 80: [73], 84: [77], 88: [80], 91: [80], 107: [81], 123: [79]}
CHORDS = {28: [68, 73, 76, 80], 30: [68, 73, 76, 80], 60: [68, 72, 75, 80], 62: [68, 72, 75, 80], 92: [73, 77, 80, 85], 94: [73, 77, 80, 85], 108: [73, 78, 85], 110: [73, 78, 85], 124: [73, 79, 85], 126: [73, 79, 85]}
BASS = {0: [37], 2: [44], 4: [37], 6: [44], 8: [37], 10: [44], 12: [37], 14: [44], 16: [37], 18: [44], 20: [37], 22: [44], 24: [37], 26: [44], 28: [37, 49], 30: [44], 32: [36], 34: [44], 36: [36], 38: [44], 40: [36], 42: [44], 44: [36], 46: [44], 48: [36], 50: [44], 52: [36], 54: [44], 56: [36], 58: [44], 60: [36, 48], 62: [44], 64: [35], 66: [44], 68: [35], 70: [44], 72: [35], 74: [44], 76: [35], 78: [44], 80: [35], 82: [44], 84: [35], 86: [44], 88: [35], 90: [44], 92: [35, 47], 94: [44], 96: [33], 98: [45], 100: [33], 102: [45], 104: [33], 106: [45], 108: [33], 110: [45], 112: [33], 114: [45], 116: [33], 118: [45], 120: [33], 122: [45], 124: [33], 126: [45]}


def arp_vel(step):
    return 62 + 2 * (step // 16) + (3 if step % 4 == 3 else 0)


def mel_vel(step):
    return 102 + 2 * (step // 16)


def chord_vel(step):
    if step < 32:
        return 114
    if step < 64:
        return 118
    if step < 96:
        return 122
    if step < 112:
        return 124
    return 126


def bass_vel(step, count):
    if count > 1:
        return 100
    return 98 if step % 4 == 0 else 88


for layer, table, fn in (("arp", ARP, arp_vel), ("melody", MELODY, mel_vel),
                         ("chords", CHORDS, chord_vel)):
    for st, notes in table.items():
        vels[layer][str(st)] = [fn(st) for _ in notes]
for st, notes in BASS.items():
    vels["bass"][str(st)] = [bass_vel(st, len(notes)) for _ in notes]
for b in range(8):
    for off, notes in ((0, [36, 42]), (4, [42]), (8, [36, 38, 42]), (12, [42])):
        st = b * 16 + off
        vels["drums"][str(st)] = [84 if n == 36 else 76 if n == 38 else 44
                                  for n in notes]

CYCLES = 5
for cyc in range(CYCLES):
    base = cyc * CYCLE_S
    for bar in range(8):
        bb = base + bar * BAR
        # drums — the LoopProof pulse (our format's spine, not the score's)
        add(bb, 9, 36, 0.09, 84)
        add(bb + 8 * STEP, 9, 36, 0.09, 84)
        add(bb + 8 * STEP, 9, 38, 0.09, 76)
        for s in (0, 4, 8, 12):
            add(bb + s * STEP, 9, 42, 0.05, 44)
    if cyc >= 1:  # bass, on its verified steps
        for st, notes in BASS.items():
            for n in notes:
                add(base + st * STEP, 1, n, 0.95 * 2 * STEP,
                    bass_vel(st, len(notes)) + rng.randint(-3, 3))
    if cyc >= 2:  # the rolling arpeggio stream, verified steps
        for st, notes in ARP.items():
            for n in notes:
                add(base + st * STEP + rng.uniform(-0.002, 0.004), 3, n,
                    0.92 * STEP, arp_vel(st) + rng.randint(-3, 3))
    if cyc >= 3:  # the crest chords
        for st, notes in CHORDS.items():
            for j, n in enumerate(notes):
                add(base + st * STEP + j * 0.006, 0, n, 0.95 * 2 * STEP,
                    chord_vel(st) + rng.randint(-3, 3))
    if cyc >= 4:  # melody — the rolling top, stated once as the loop closes
        for st, notes in MELODY.items():
            for n in notes:
                dur = 0.95 * 2 * STEP
                vel = mel_vel(st)
                add(base + st * STEP, 2, n, dur, vel + rng.randint(-2, 2))
                expected.append({"note": n, "onset": round(base + st * STEP, 3),
                                 "dur": round(dur, 3), "vel": vel})

# ending — final C# minor sonority, struck once and left ringing
end_t = CYCLES * CYCLE_S + 0.35
add(end_t, 1, 37, 2.2, 95)
add(end_t, 1, 49, 2.2, 95)
for j, n in enumerate((61, 64)):
    add(end_t + j * 0.012, 0, n, 2.2, 82)
add(end_t, 2, 68, 2.2, 106)
expected.append({"note": 68, "onset": round(end_t, 3), "dur": 2.2, "vel": 106})


def emit(name, chans):
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    msgs = []
    for (t, ch, n, d, v) in events:
        if ch not in chans:
            continue
        msgs.append((t, mido.Message("note_on", channel=ch, note=n,
                                     velocity=v, time=0)))
        msgs.append((t + d, mido.Message("note_off", channel=ch, note=n,
                                         velocity=0, time=0)))
    msgs.sort(key=lambda x: x[0])
    last = 0
    for t, m in msgs:
        m.time = t - last
        last = t
        tr.append(m)
    tr.append(mido.MetaMessage("end_of_track", time=0))


t0 = mid.tracks[0]
for ch, prog in ((0, 0), (1, 32), (2, 73), (3, 0), (9, 0)):
    t0.append(mido.Message("program_change", channel=ch, program=prog, time=0))

emit("melody+chords", {0, 2, 3})
emit("bass+drums", {1, 9})

out = "moonlight3_v1.mid"
mid.save(out)
with open("moonlight3_expected.json", "w") as f:
    json.dump({"song": "Moonlight Sonata, 3rd movement (verified Mutopia Op. 27 No. 2)",
               "melody": expected}, f, indent=1)
with open("moonlight3_vels.json", "w") as f:
    json.dump(vels, f, indent=1)
print("wrote", out, "duration ~", round(mido.MidiFile(out).length, 1), "s;",
      len(expected), "expected melody notes for the output audit")
