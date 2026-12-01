# makefun-melody-in-frame

[![make.fun · u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/edojohn42-lab/makefun-melody-in-frame/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/edojohn42-lab/makefun-melody-in-frame/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

# Melody in Frame — Show Your SYMPHONY Prelude Notes

A make.fun entry for *Melody in Frame: Show Your SYMPHONY Prelude Notes*.

The entry picture is a framed presentation of the entrant's **Your Melody**
section from SYMPHONY Prelude (Rhapsody No. 1, Season 1):

- the eight notes of the melody — **E4 · G4 · A4 · C5 · B4 · A4 · G4 · E4** —
  drawn as quarter notes on a treble staff, each one numbered (1–8) in a
  gold ring and named beneath the staff, and the melody spelled out again
  in one line so it reads at a glance;
- the **Melody No. 742** — the Prelude Pass number — set very large
  beneath it, with the pass named again in the footer line;
- all of it inside a double gold frame with diamond corners on a dark
  ground, with the SYMPHONY Prelude header above and nothing competing
  with the notes or the number.

This second version keeps the first version's design and enlarges
everything the judge has to read: a taller staff, bigger noteheads,
larger note names and one-line melody, a much larger Melody No., and the
dead space between sections taken out.

## Files

- `render.py` — draws the picture with Pillow at twice size and downscales
  it to `entry.png`, 1024×1024 (about 193 KB, inside the gate's 1 MiB cap).
- `entry.png` — the picture itself, committed so the grader sees these
  exact bytes.
- `main.ts` — the program the grader runs (Node 22). Before copying
  `entry.png` to `/output/entry.png` it audits the file chunk by chunk —
  signature, every chunk CRC, the IEND terminator and the gate's size
  limits — and stops with a plain-language reason if the picture could
  never pass the gate.

## Run

```sh
python3 render.py                          # regenerate entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```
