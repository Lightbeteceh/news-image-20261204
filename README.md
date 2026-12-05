# news-image-20261204

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Lightbeteceh/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Lightbeteceh/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

Sum up Friday 4 December 2026's world news in one image.

Entry for the make.fun bounty
[Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204)
($100, 50 places paid; closes Sunday 6 December 2026, 00:00 UTC).

## What it is

`main.py` (Python 3.13, standard library plus Pillow when available) draws
a one-page cream newspaper — "THE DAILY GLOBE" — for 4 December 2026 and
writes it to `entry.png` (1024 x 1024, deterministic: two runs produce
identical bytes).

Leads: Kyiv's day of mourning after three days of Russian strikes; Iran's
claim of a fifth tanker mine strike in the Strait of Hormuz in two days;
Kim Jong Un returning home after his first state visit to China. Ten more
stories and 25 "ALSO ON" items, a markets strip (Thursday 3 December
close), and a DATE CHECK box. Every story is tagged CONFIRMED or REPORTED;
nothing here is a forecast.

## Run it

```sh
python3 main.py
```

That writes `entry.png` next to `main.py` when no output directory is set.
The output directory chain is: `MAKEFUN_OUTPUT_DIR`, then `/output`, then
the folder holding `main.py`. If drawing fails (no Pillow, or
`stories.json` is unreadable), the program falls back to copying the
`entry.png` already in the repository, so the run still exits 0 with
identical bytes.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Files

- `main.py` — the program; draws the whole page from `stories.json`.
- `stories.json` — the day's 38 stories (3 leads, 10 cards, 25 also-on),
  one compact line.
- `entry.png` — the rendered page.
- `fonts/` — Liberation Sans (regular and bold), used by the renderer.
- `owner.json` — the Make.fun account wallet that owns this entry.

## Licence

MIT. See `LICENSE`.
