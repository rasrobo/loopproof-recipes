# Contributing to LoopProof

LoopProof grows by its community: contributors write the recipes,
fill the song catalog, and — over time — govern the project
(see `GOVERNANCE.md`). One rule shapes everything here:

**Discussion first.** Every contribution starts as a conversation,
not a pull request. A large unannounced PR gets closed on process,
no matter how good it is.

## The flow

1. **Open an issue first.** For a new recipe, use the *Recipe
   proposal* template. For a song the catalog lacks, use the
   *Song-gap request* template — you can claim the gap yourself or
   leave it for another contributor. Say what you want to build and
   how it fits the material line below.
2. **Wait for a maintainer's go-ahead.** The discussion settles the
   scope before any work starts. Maintainers may ask for a smaller
   first step.
3. **Send a small, focused PR** that does the one thing the issue
   agreed. Link the issue. Small PRs get reviewed; sweeping ones get
   sent back to the issue.
4. **Sign off and attest** (below). A PR without the attestation and
   sign-off is not merged.

## The material line — what a recipe may deconstruct

Only two kinds of songs, ever:

- **Your own original songs.** You wrote it, you own it, you attest
  to it (below). This is how the catalog grows: the community fills
  the gaps with their own songs — no single person makes them all.
- **Public-domain or traditional material**, built from a verified
  public-domain score, with the source named in the tutorial.

Never: a song still under someone else's copyright. No melody or
lyric transcription of a protected work, in whole or in part. If you
are not sure a song is clear, ask in the issue — before building.

## The no-audio rule

Contributions contain knowledge, never sound. **No audio files** —
no recordings, no rendered performances, no samples — in any PR, in
any form. A recipe is the score, the steps, and the proof described
below; the sound happens when someone plays it.

## What a recipe is

One folder per song under `recipes/<song-slug>/`:

- `TUTORIAL.md` — the written tutorial: the song decomposed into
  steps, one layer at a time (drums, chords, bass, figures, melody,
  as the song calls for), each step with a **checkpoint** — the
  visible state that proves the step landed. The tutorial names its
  source: for public-domain material, the verified score it was
  built from; for an original, the contributor's own score.
- `recipe.py` — the machine-readable recipe that builds the song's
  MIDI.
- `spec.json` — the song's specification the checks run against.

A recipe ships only when it meets the **prove-it standard**: the
produced MIDI passes the composition check note for note, and the
tutorial, followed step by step in a screen recording of the free
0700-AAM simulator, produces the song. The song is the proof — a
recipe nobody can follow to the finished song is not finished.

Any public surface describing the recipe (tutorial, video
description, post) carries this line verbatim:

> Unofficial project — LoopProof and the 0700-AAM simulator are
> unaffiliated with Behringer and are not endorsed by Behringer or
> Music Tribe. Behringer and KICK are trademarks of their respective
> owners.

## Attestation and sign-off

Every PR carries both of these, in the PR description:

**Originality attestation** — paste and complete:

> I attest that this contribution is my own original work, or is
> built entirely from public-domain / traditional material from the
> source named in it. It contains no third-party copyrighted
> material, no transcription of a protected work, and no audio
> files. I have the right to contribute it under the project's
> licenses.

**Sign-off** — add a `Signed-off-by: Your Name <you@example.com>`
line (the Developer Certificate of Origin mechanic): it certifies
you wrote the contribution or otherwise have the right to submit it
under the project's licenses.

By contributing, you agree your contribution is licensed on the
project's terms: content under CC BY-NC 4.0 (`LICENSE`), code under
`LICENSE-CODE.md`.

## Videos

Make videos with the format freely — on **your own channel**, under
your own name. The LoopProof name and badge mark curated work only;
how that works, and how a community video gets invited to the
official channel, is in `BRAND.md`.
