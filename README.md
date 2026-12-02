# makefun-melody-in-frame

[![make.fun · u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/edojohn42-lab/makefun-melody-in-frame/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/edojohn42-lab/makefun-melody-in-frame/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

# Melody in Frame — Show Your SYMPHONY Prelude Notes

A make.fun entry for *Melody in Frame: Show Your SYMPHONY Prelude Notes*.

The entry picture is a framed presentation of the entrant's own
**Your Melody** section from SYMPHONY Prelude (Rhapsody No. 1,
Season 1) — the melody the chain itself derives for **Prelude Pass
No. 841**, the entrant's pass: keccak256 of the holder's wallet
address chooses the notes from the C-major pentatonic scale and the
beats from the hash bytes (an even byte is a half beat, an odd byte a
full beat). The picture prints that derivation on its face, so every
datum can be checked against the PreludeRegistry contract on
BNB Chain.

- the eight notes of the melody — **A5 · G4 · D5 · C4 · G5 · D4 ·
  D5 · A4** — on a treble staff with a real clef, at their true
  values: quarter notes for the full beats (1, 3, 5, 7, 8), flagged
  eighth notes for the half beats (2, 4, 6), ledger lines for A5
  above the staff and middle C below it, each note numbered (1–8)
  in a gold ring and named with its value beneath the staff;
- a card for every note carrying its beat as the headline, its
  frequency, the step in semitones from the note before
  (START · −14 · +7 · −14 · +19 · −17 · +12 · −5) and its degree in
  the C-major pentatonic scale (5 · 4 · 2 · 1 · 4 · 2 · 2 · 5), with
  a legend line explaining every abbreviation on the picture itself;
- the melody's pitch contour — it opens on its highest note A5,
  plunges to its lowest, C4, leaps nineteen semitones back up to G5
  and settles on A4 — plotted on its beat grid beside the
  **Melody No. 841**, the Prelude Pass number, set large in its own
  gold-edged panel;
- the totals the rhythm fixes: 8 notes · 6.5 beats · tempo 1 beat =
  0.45 s · total 2.93 s;
- all of it inside a double gold frame on a dark ground, with the
  SYMPHONY Prelude header above.

## Files

- `render.py` — draws the picture with Pillow at twice size,
  downscales it and quantises it to a 256-colour palette (the design
  is flat; the bytes saved matter to the contest's smaller-file
  tie-break), writing `entry.png`, 1024×1024, about 122 KB, inside
  the gate's 1 MiB cap.
- `entry.png` — the picture itself, committed so the grader sees
  these exact bytes.
- `main.ts` — the program the grader runs (Node 22). Before copying
  `entry.png` to `/output/entry.png` it audits the file chunk by
  chunk — signature, every chunk CRC, the IEND terminator and the
  gate's size limits — and stops with a plain-language reason if the
  picture could never pass the gate.
- `REPORT.md` — the build report, with the exact data printed on
  the picture audited line by line against the on-chain facts.

## Run

```sh
python3 render.py                          # regenerate entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```
