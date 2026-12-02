"""Moonlight Sonata, 1st movement — recipe v2, built from a VERIFIED source, not from memory.

Source: Mutopia Project, Mutopia-2007/02/11-276, typeset by Stewart
Holmes (CC BY-SA 2.5) — LilyPond engraving after Berners, 1908
(ed. A. Winterberger) of Beethoven Op. 27 No. 2, downloaded from
mutopiaproject.org (file: song-session-06-moonlight/source/
moonlight1.mid, LilyPond output at 384 ticks/beat, 2/2; SHA-256
a34e969c4957f0e9e98fc9ff0278cc1284931bdae6d463469797faa2b73a9c5c).
Cross-checked note-for-note on the opening bars against KernScores
(CCARH, Stanford) Humdrum **kern for the same movement
(sonata14-1.krn: *M2/2, *MM54, key signature f#c#g#d#), which agrees
on the bar 1 bass octave, the triplet figure and the bar 3-4 harmony.

Extracted from that file (absolute triplet-eighth steps of the
excerpt, 168 steps = 14 bars of 2/2, 12 triplet steps per bar): the
continuous triplet arpeggio figure (168 notes — the bar 9 step 2 E4,
absorbed into the held melody E4 in the MIDI, was restored from the
LilyPond topsecondary voice and the KernScores bar 9), the bass
octaves/chords (45 notes at 23 onsets), and the melody that enters
at bar 5 (23 notes). Two documented grid adaptations: (1) the
melody's dotted-eighth + sixteenth attacks (bars 5, 6, 10, 11) fall
between triplet steps (x.25) and are placed on the nearest step,
preserving pitch and the figure's total length; (2) the chord layer
is an editorial voicing of the verified harmony, as in Für Elise.

Tempo: *MM54 in the KernScores file is a half-note tempo in 2/2 —
108 quarter notes per minute, so one triplet step lasts
60/108/3 = 0.1852 s and the 14-bar cycle lasts 31.1 s.

The source MIDI is flat-velocity (all 127; LilyPond does not encode
the score's dynamics), so dynamics here are editorial and documented
as such: sempre pianissimo throughout, a small swell under the
second melody group (bars 10-12), no crescendo out of the character
of the movement. Pitches and rhythms are the verified file's.

Layering (LoopProof format): drums + chords from cycle 0, bass
cycle 1, triplet arpeggios cycle 2, melody cycles 3-4 (the statement
repeats, as the loop returns), final C# minor sonority to close.
Melody rides the flute lead (GM 73) so it sings over the triplets —
the RUBRIC separation rule, because in the score the melody and the
triplets share one staff and one hand.

Performance sources (control-source clarity rule): EVERY layer is
played on the PADS (Stage B amendment, 2026-12-01 — the simulator
writes its pattern from the pads only); each layer keeps its own
keygroup and voice, which is what makes every note's source
unambiguous in the tutorial. See TUTORIAL.md.

V2 (2026-12-01): the chord layer was re-voiced after an integrity
audit against the verified score found the v1 voicings clashed with
it (a B-major triad against bar 2's C-sharp-minor harmony; foreign
tones in bars 11-13; long sustains rubbing the triplet figure's
passing tones in bars 2, 4, 8, 11-14). Every v2 voicing uses only
tones of the score's harmony for its segment, and chord holds are
shortened (3.8 steps) to clear the figure. The bass keygroup
adaptation of the performance (struck pattern an octave up at 12
onsets, two E3 roots unstruck) is disclosed in TUTORIAL.md step 4;
this recipe carries the written pitches throughout.
"""
import json
import random

import mido

STEP = 60.0 / 108.0 / 3              # one triplet eighth, seconds
BAR = 12 * STEP
CYCLE_S = 168 * STEP                 # 31.1 s — the 14-bar excerpt
BPM = 108.0                          # quarter notes (= *MM54 half notes in 2/2)

mid = mido.MidiFile(ticks_per_beat=480)
meta = mido.MidiTrack()
mid.tracks.append(meta)
meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))


def ticks(sec):
    return int(sec * (BPM / 60.0) * 480)


events = []  # (time_ticks, channel, note, dur_ticks, velocity)
expected = []  # melody notes in song seconds, for the output audit


def add(t, ch, n, dur, vel):
    events.append((ticks(t), ch, n, ticks(dur), vel))


rng = random.Random(14)

# ---- verified excerpt tables (step -> pitch), from the Mutopia file ----
MELODY = {57: (68, 2), 59: (68, 1), 60: (68, 9), 69: (68, 2), 71: (68, 1), 72: (68, 6), 78: (69, 6), 84: (68, 6), 90: (66, 3), 93: (71, 3), 96: (64, 3), 117: (67, 2), 119: (67, 1), 120: (67, 9), 129: (67, 2), 131: (67, 1), 132: (67, 9), 141: (66, 3), 144: (66, 6), 150: (67, 3), 153: (64, 3), 156: (66, 6), 162: (66, 6)}
BASS = {0: [37, 49], 12: [35, 47], 24: [33, 45], 30: [30, 42], 36: [32, 44], 42: [32, 44], 48: [37, 44, 49], 60: [36, 44, 48], 72: [37, 49], 78: [30, 42], 84: [35, 47], 90: [35, 47], 96: [40, 52], 108: [40, 52], 120: [38, 50], 132: [36, 48], 135: [35, 47], 138: [34, 46], 144: [35, 47], 150: [40], 153: [43], 156: [42], 162: [30, 42]}
ARP = {0: 56, 1: 61, 2: 64, 3: 56, 4: 61, 5: 64, 6: 56, 7: 61, 8: 64, 9: 56, 10: 61, 11: 64, 12: 56, 13: 61, 14: 64, 15: 56, 16: 61, 17: 64, 18: 56, 19: 61, 20: 64, 21: 56, 22: 61, 23: 64, 24: 57, 25: 61, 26: 64, 27: 57, 28: 61, 29: 64, 30: 57, 31: 62, 32: 66, 33: 57, 34: 62, 35: 66, 36: 56, 37: 60, 38: 66, 39: 56, 40: 61, 41: 64, 42: 56, 43: 61, 44: 63, 45: 54, 46: 60, 47: 63, 48: 52, 49: 56, 50: 61, 51: 56, 52: 61, 53: 64, 54: 56, 55: 61, 56: 64, 57: 56, 58: 61, 59: 64, 60: 56, 61: 63, 62: 66, 63: 56, 64: 63, 65: 66, 66: 56, 67: 63, 68: 66, 69: 56, 70: 63, 71: 66, 72: 56, 73: 61, 74: 64, 75: 56, 76: 61, 77: 64, 78: 57, 79: 61, 80: 66, 81: 57, 82: 61, 83: 66, 84: 56, 85: 59, 86: 64, 87: 56, 88: 59, 89: 64, 90: 57, 91: 59, 92: 63, 93: 57, 94: 59, 95: 63, 96: 56, 97: 59, 98: 64, 99: 56, 100: 59, 101: 64, 102: 56, 103: 59, 104: 64, 105: 56, 106: 59, 107: 64, 108: 55, 109: 59, 110: 64, 111: 55, 112: 59, 113: 64, 114: 55, 115: 59, 116: 64, 117: 55, 118: 59, 119: 64, 120: 55, 121: 59, 122: 65, 123: 55, 124: 59, 125: 65, 126: 55, 127: 59, 128: 65, 129: 55, 130: 59, 131: 65, 132: 55, 133: 60, 134: 64, 135: 55, 136: 59, 137: 64, 138: 55, 139: 61, 140: 64, 141: 54, 142: 61, 143: 64, 144: 54, 145: 59, 146: 62, 147: 54, 148: 59, 149: 62, 150: 55, 151: 59, 152: 61, 153: 52, 154: 59, 155: 61, 156: 54, 157: 59, 158: 62, 159: 54, 160: 59, 161: 62, 162: 54, 163: 58, 164: 61, 165: 54, 166: 58, 167: 61}
CHORDS = {0: [61, 64, 68], 12: [61, 64, 68], 24: [57, 61, 64], 30: [57, 62, 66], 36: [56, 60, 63], 48: [61, 64, 68], 60: [56, 60, 63], 72: [61, 64, 68], 78: [57, 61, 66], 84: [56, 59, 64], 96: [59, 64, 68], 108: [59, 64, 67], 120: [59, 62, 67], 132: [60, 64, 67], 135: [59, 64, 67], 138: [58, 61, 64], 144: [59, 62, 66], 150: [55, 59, 64], 156: [59, 62], 162: [58, 61, 66]}

CYCLES = 5
for cyc in range(CYCLES):
    base = cyc * CYCLE_S
    for bar in range(14):
        bb = base + bar * BAR
        lag = rng.uniform(-0.004, 0.008)
        # drums — the LoopProof pulse (our format's spine, not the score's)
        add(bb, 9, 36, 0.09, 84)
        add(bb + 6 * STEP, 9, 36, 0.09, 84)
        add(bb + 6 * STEP, 9, 38, 0.09, 76)
        for s in (0, 3, 6, 9):
            add(bb + s * STEP, 9, 42, 0.05, 44)
    # chords — editorial voicings of the verified harmony, per half-bar
    for st, notes in CHORDS.items():
        for j, n in enumerate(notes):
            add(max(0.0, base + st * STEP + lag) + j * 0.012, 0, n, 3.8 * STEP,
                62 + rng.randint(-5, 5))
    if cyc >= 1:  # bass octaves/chords, on their verified steps
        for st, notes in BASS.items():
            for n in notes:
                add(base + st * STEP, 1, n, 0.95 * 6 * STEP, 92)
    if cyc >= 2:  # the continuous triplet figure, verified steps
        for st, n in ARP.items():
            add(base + st * STEP + rng.uniform(-0.004, 0.008), 3, n,
                0.95 * STEP, 56 + rng.randint(-4, 4))
    if cyc >= 3:  # melody — the statement, twice, with its sustains
        for st, (n, dsteps) in MELODY.items():
            vel = 102
            if dsteps >= 6:
                vel = 106
            if 108 <= st < 144:
                vel += 5             # the bars 10-12 swell (editorial)
            t = base + st * STEP
            dur = dsteps * 0.95 * STEP
            add(t, 2, n, dur, vel + rng.randint(-3, 3))
            expected.append({"note": n, "onset": round(t, 3),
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

out = "moonlight_v2.mid"
mid.save(out)
with open("moonlight_expected.json", "w") as f:
    json.dump({"song": "Moonlight Sonata, 1st movement (verified Mutopia Op. 27 No. 2)",
               "melody": expected}, f, indent=1)
print("wrote", out, "duration ~", round(mido.MidiFile(out).length, 1), "s;",
      len(expected), "expected melody notes for the output audit")
