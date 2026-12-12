---
name: Maintainer standing proposal
about: Propose a contributor for maintainer standing — granted by the current maintainers, by discussion and consensus.
title: "Maintainer standing proposal: <candidate>"
labels: governance, maintainer-standing
---

<!-- Standing is earned through the work and granted by the current
maintainers through discussion and consensus — see GOVERNANCE.md and
governance/maintainers.json. Nobody is appointed, nobody votes, and
no approval from outside the maintainer group is needed or sought. -->

## The candidate

- **GitHub:** @<!-- candidate handle -->
- **Proposed by:** @<!-- your handle — a maintainer, or the candidate -->

## The earned standing — evidence

Link the work. Standing is earned in the open, by the work:

- **Proven recipes** (merged recipe PRs, each proven in the
  simulator):
  - <!-- link -->
- **Reviews held to the rubric** (PR reviews, curation calls):
  - <!-- link -->
- **Sustained participation** (issues discussed, discussions led,
  over what period):
  - <!-- link / describe -->

## Discussion

Discussion happens here, in the open. Questions, support, and
objections all belong in this thread — an objection raised anywhere
else does not count, and an objection raised here is answered here.

## Consensus checklist

Every current maintainer signs off below, or raises an objection in
the discussion. Consensus means **agreement with no sustained
objection** — an objection is answered in the discussion until it is
resolved or withdrawn; it is never overridden by a vote count.

- [ ] @rasrobo — I have read the discussion and I consent (no objection).

- **Objections:** <!-- Must read "none" or "all resolved" (with links
  to where each was resolved) before the grant PR opens. -->

## The grant

When the checklist is complete and objections read none / all
resolved:

1. Open a pull request that edits **only**
   `governance/maintainers.json` — one commit adding the candidate
   to `maintainers` (handle, today's date, a one-line basis).
2. Link this issue in the PR. The PR needs one approving review from
   a code owner of the governance paths who is not the PR author —
   GitHub enforces this via `.github/CODEOWNERS`, which is generated
   from the roster.
3. Merge. The site rebuild renders the new roster on the Governance
   page, and the candidate is a maintainer — with code-owner rights
   on the governance paths from the next build.
