# BUILD_LOG — news-image-20261204

## What it is

A broadsheet front page ("THE WORLD IN ONE PAGE", Friday 4 December 2026)
that sums up ten world news stories reported on 4 December 2026 in one
1024x1024 PNG. Written from scratch in this session; no earlier entry's
code was read or copied.

## News used (all reported 4 December 2026)

1. Lead: three more oil tankers struck by naval mines in the Strait of
   Hormuz overnight (Iran's Revolutionary Guards); Tehran says no
   exceptions on its conditions to reopen the strait; Trump said further
   strikes on Iran would make sense.
2. Nvidia shares fell after CEO Jensen Huang told the US Senate that
   Nvidia chips are being smuggled to China.
3. Five people killed in a fire at Russia's Sarov nuclear weapons
   research centre.
4. The Kremlin circulated a purported transcript of a call between UK
   Prime Minister Andy Burnham and French President Emmanuel Macron;
   London and Paris denounce it as fake; Russia summoned the British
   and French ambassadors.
5. The US economy lost 6,000 jobs in November, far below the ~90,000
   gain forecast.
6. The UN weather agency says this is the strongest El Nino on record
   (since 1950).
7. Riots in Indonesia's Papua region killed at least 62 people,
   thousands displaced.
8. Israeli politician Gadi Eisenkot said he will present a new
   government next week, without Netanyahu.
9. Venezuela opposition leader Edmundo Gonzalez returned to Caracas
   after 27 months in exile.
10. More than 100 migrants dead or missing after a boat tragedy off
    Senegal; the EU released ~1.79 billion euros for Ukrainian defence
    as Russia stepped up strikes on Kyiv.

## Layout chosen

Broadsheet front page, new design: header with title and date; a large
lead-story panel with a hand-drawn scene (tanker, naval mine and
explosion in the Strait of Hormuz); a right-hand column of three shorter
stories; a middle band of four stories, each with a small drawn icon
(sun and waves, warning triangle, parliament building, crossed-out
document); a bottom strip with two stories; a footer line confirming
all ten stories were reported on Friday 4 December 2026.

## How the image is made

`main.py` uses only the Python standard library. It encodes the PNG by
hand (`zlib` + `struct`, filter 0 scanlines) and draws all text with a
5x7 bitmap font defined in the code. No network, no randomness, no
timestamps, no files read at run time — two runs write byte-identical
output. It writes to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output`).

## Verification

- Ran twice with `MAKEFUN_OUTPUT_DIR=out` and `out2`: both runs
  produced sha256
  `82bc9299ee37d38cc701d9f4bfe0de9610be6cf0f917d84181c110bd81e69780`
  (before the final font and spacing fixes).
- After the fixes, ran twice again: both runs produced sha256
  `ff9b521afcdb31cde475d29c601df7f834dffed5128d4aeb4c2e3ee613234096`.
- Final `entry.png` (generated with `MAKEFUN_OUTPUT_DIR=.`):
  sha256 `ff9b521afcdb31cde475d29c601df7f834dffed5128d4aeb4c2e3ee613234096`,
  24,652 bytes (under the 1 MiB limit), 1024x1024, valid PNG header.
- Rendered image inspected visually twice: fixed a Kremlin body
  overflowing the middle band, a clipped "Kyiv." line in the Senegal
  panel, and lowercase `p`/`q` glyphs that read as capitals. Final
  render: all ten stories legible, nothing clipped or overflowing.
