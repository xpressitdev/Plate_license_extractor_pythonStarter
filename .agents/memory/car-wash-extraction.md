---
name: Car wash plate/brand/model extraction
description: Real-world note formats in the Cuci Xpress dataset and the rules that keep extraction accurate without false positives.
---

# Note formats in the real data
Customers rarely write full Indonesian plates. The `Item Notes` column mostly contains
abbreviated forms, so extraction must handle (in order of confidence):
- Full plate: `B 1234 ABC`
- Area letter + suffix + digits: `BC8`, `BAH4480`, `BBB7807`
- Area letter + digits only: `B92`, `B4062` (the most common form)
- Bare digit fragments: `4195`, `8963` (customer wrote only the number)
Many notes are model-only (`VIOS`, `ALPHARD`) or brand-only (`VW`, `AUDI`).

# Plate-extraction rules (must hold)
- Every plate pattern MUST require at least one digit, so brand/model words
  (BMW, BRIO, BT-50) never match as plates.
- Min plate length 3 — `B8` (len 2) is too ambiguous to accept.
- Bare-number fallback only fires when no lettered plate is found, and only for
  standalone 3-4 digit numbers (boundaries prevent matching `320` inside `320i`).
- **Why:** rejecting <4-char plates and lacking a `B`+digits-only pattern was the
  original bug — ~26k notes with short plates were silently dropped.

# Brand inference (model -> brand)
- Auto-built from `VEHICLE_BRANDS` via `build_model_to_brand_map()`; a model token
  implies its brand only if the token maps to exactly one brand.
- Exclusions that MUST stay or false positives return:
  - Generic tokens (`sport`, `gt`, `cross`, `note`, `touring`...) via `AMBIGUOUS_MODEL_TOKENS`.
  - Purely numeric model names (Peugeot `2008`/`3008`) — they collide with bare
    plate-number fragments and would mislabel plates as Peugeot.
  - Tokens shorter than 4 chars unless they're a distinctive letter+digit code
    (`q7`, `xc60`, `x3`, `k5`) — bare digits/initials are excluded.

# Validation approach
Always measure fill-rate on a random sample of the real file (`Master Data Cuci
Xpress Sales`) before/after, and eyeball ~30 rows for false positives. Processing
the full 86k-row file can exceed a 120s shell timeout — sample instead.
