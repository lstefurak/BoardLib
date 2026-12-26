# BoardLog UX Redesign — Task Checklist

Tracks [plan.md](plan.md). Last reconciled with the code on 2026-12-24.

The app moved on after this plan was written, so some items were replaced
rather than built. `[x]` is in the code, `[ ]` is still open, and replaced items
are listed under each phase with what exists instead.

## Phase 0 — Baseline

- [x] Wrong knock says "The door stays shut."; a right one opens the room
- [x] 401 (Tension login), 403 (session), server and network errors each get
  their own message
- [x] CSV load works; a bad or empty CSV shows an error and keeps the current
  dashboard
- [x] Lock clears the session token and the password field

Replaced:

- Separate gate phrase and access key in the page → one knock, exchanged for a
  session token (PR #11)
- Session ends with the tab → optional "Keep me signed in on this device"
  (PR #18)
- Password cleared after every fetch → cleared after a successful fetch, kept
  after a failure so it can be retried

## Phase 1 — Form fix + password-manager flow

- [x] The form holds only the Tension username and password, with the right
  `autocomplete` values
- [x] Stacked fields, one full-width submit button
- [x] No sideways overflow at 375 / 768 / 1024 / 1280 px
- [ ] Test by hand: a password manager saves and fills exactly the Tension
  username and password, and never offers to save the knock

Replaced:

- Access-key dialog and "Room access" line → not needed; the page never handles
  the key (PR #11)
- Endpoint URL under "Advanced" → set in `site.config.js`, not shown
- Show/hide button inside the input → sits beside it

## Phase 2 — Identity and header

- [x] Inline-SVG mark (board holds) in the header
- [x] Compact header: mark + "The Board Room" + Lock
- [x] Lock button has a `title` saying what it does
- [ ] Mark on the gate page
- [ ] Gate restyled as a single centered card (it is still two columns)
- [ ] Three-step rail and status pill. Worth deciding whether these are still
  wanted now that there is only one knock and one form

## Phase 3 — Feedback states

- [x] Status banner with muted / busy / good / error tones, no inline colors
- [x] The gate has its own status line, including "Your session expired"
- [x] Submit button spinner, plus elapsed seconds in the status banner
- [x] The connect card tucks away after a load; "Load different data" brings it
  back
- [x] Dashboard view tabs have ARIA roles
- [ ] Arrow-key movement between those tabs

Replaced:

- Live / CSV source tabs → a "Load a CSV file instead" section below the form

## Phase 4 — Dashboard polish + CSV drop

- [x] Drop a CSV anywhere on the page once inside, with an overlay while dragging
- [x] All-time climbs table: sticky header, badges, column sorting, angle filter
  (PRs #8, #9, #14)
- [ ] Sessions tab climbs table: sticky header, zebra rows, send/attempt and
  benchmark badges
- [ ] Date as a heading beside the session picker
- [ ] Stat card icons and hover elevation
- [ ] Illustrated empty state for the grade chart
- [ ] Visible focus style on every control (chips, sort buttons, climb rows and
  the login fields have one; others use the browser default)

## Phase 5 — Verify

- [x] CSP unchanged, no new scripts or remote URLs (`tests/test_docs_csp.py`)
- [x] Tests run on every pull request (`.github/workflows/tests.yml`)
- [ ] Firefox pass (only Chromium has been checked)
