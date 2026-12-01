# makefun-melody-in-frame

[![make.fun · u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/edojohn42-lab/makefun-melody-in-frame/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/edojohn42-lab/makefun-melody-in-frame/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

# Melody in Frame — Show Your SYMPHONY Prelude Notes

A make.fun entry for *Melody in Frame: Show Your SYMPHONY Prelude Notes*.

The entry picture is a framed presentation of the entrant's **Your Melody**
section from SYMPHONY Prelude (Rhapsody No. 1, Season 1):

- the eight notes of the melody — **E4 · G4 · A4 · C5 · B4 · A4 · G4 · E4** —
  on a treble staff with a real clef and standard stem directions, each
  note numbered (1–8) in a gold ring and named beneath the staff;
- a card for every note carrying the data the pitches themselves
  determine: its frequency, the step in semitones from the note before
  (START · +3 · +2 · +3 · −1 · −2 · −2 · −3) and its scale degree in
  C major (3 · 5 · 6 · 1 · 7 · 6 · 5 · 3), with a legend line explaining
  every abbreviation on the picture itself;
- the melody's arch drawn as a pitch contour — the line climbs to its
  peak at C5 and settles home to E4 — beside the **Melody No. 742**, the
  Prelude Pass number, set large in its own gold-edged panel;
- all of it inside a double gold frame on a dark ground, with the
  SYMPHONY Prelude header above.

The picture prints no durations, tempo or time signature: those belong
to the entrant's SYMPHONY section and are not in this entry's records,
so rather than invent them the frame annotates only what the eight
pitches prove. The full reasoning is in `ANALYSIS.md`.

## Files

- `render.py` — draws the picture with Pillow at twice size, downscales
  it and quantises it to a 256-colour palette (the design is flat; the
  bytes saved matter to the contest's smaller-file tie-break), writing
  `entry.png`, 1024×1024, about 97 KB, inside the gate's 1 MiB cap.
- `entry.png` — the picture itself, committed so the grader sees these
  exact bytes.
- `main.ts` — the program the grader runs (Node 22). Before copying
  `entry.png` to `/output/entry.png` it audits the file chunk by chunk —
  signature, every chunk CRC, the IEND terminator and the gate's size
  limits — and stops with a plain-language reason if the picture could
  never pass the gate.
- `ANALYSIS.md` — the scoring and judging analysis behind this version.

## Run

```sh
python3 render.py                          # regenerate entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```
