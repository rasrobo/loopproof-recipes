# Governance machinery — setup record

What enforces the self-governance in `GOVERNANCE.md`, where it
lives, and exactly how it was set up — so any maintainer can verify
or re-apply it. The roster (`governance/maintainers.json`) is the
single source of truth; everything below derives from it.

## Derived at build time (no hand-editing)

The site build (`build_site.py` in the source workspace) reads the
roster and generates:

- the "Current state of the handover" section of the Governance
  page — phase, founder, maintainers, the grant flow, the lock;
- `.github/CODEOWNERS` — every maintainer in the roster owns the
  governed paths: `/governance/`, `/GOVERNANCE.md`, `/.github/`,
  `/LICENSE`, `/LICENSE-CODE.md`, `/BRAND.md`, `/COPYRIGHT.md`,
  `/WHATS-OPEN.md`;
- the consensus checklist inside the Maintainer standing proposal
  issue template — one sign-off line per current maintainer.

`governance/check_roster.py` (run by the Governance check workflow
on any PR touching those paths) fails if CODEOWNERS and the roster
disagree.

## Repository setting — applied 2026-12-12

Branch protection on `main`, applied through the GitHub API by the
founder's account (admin), and verified by reading it back:

| Setting | Value |
| --- | --- |
| Require a pull request before merging | on |
| Required approving reviews | 1 |
| Require review from Code Owners | **on** |
| Dismiss stale reviews | off |
| Require last-push approval | off |
| Enforce for administrators | **off** |
| Allow force pushes / deletions | off |

Effect: a PR that touches a governed path cannot merge without an
approving review from a code owner of that path — i.e. a maintainer
in the roster who is not the PR author. Grants therefore execute by
the maintainers' own merge; there is no founder approval step in
the flow.

To re-apply or inspect (from any machine with `gh` authenticated as
a repo admin):

```sh
gh api repos/rasrobo/loopproof-recipes/branches/main/protection
gh api -X PUT repos/rasrobo/loopproof-recipes/branches/main/protection \
  --input protection.json   # the values in the table above
```

## The one deliberate exception

**Enforce for administrators is off.** The founder's account
publishes this site by pushing `main` directly; binding admins to
the PR rule would break publishing. This is a publishing
convenience, not a governance step: no grant, roster change, or
governance decision needs or uses it — those all run through the
proposal issue and the grant PR. Whether to turn admin enforcement
on (and move publishing to a bot or a PR flow) is a Phase 2 council
decision, to be recorded here when taken.
