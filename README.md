# The World in One Day — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/zelucian/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard)
[![reward](https://make.fun/badge/news-image-20261204/zelucian/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A one-image newspaper front page summing up the world's news of **Friday 4 December 2026**: 32 stories across 5 regions, every one first reported on 4 December 2026 and named with its source. Lead story: Kim Jong Un returns home after his first state visit to China in 44 years. Also inside: a schematic world map with numbered pins, a by-region tally, a **DATE CHECK** box that visibly excludes 8 older stories (including a UN vote from 3 December *2025* that some 4 December roundups recycled), a **SOURCES DIFFER** panel showing both sides of the Hegseth report-vs-denial, and a "still to come today" strip for the RBI decision, the US jobs report and Trump's TSMC/Reagan Forum appearances.

## How it was built

`draw.py` (Pillow, authoring time only) renders the front page deterministically from the researched story list — fixed fonts, fixed layout, no network, no timestamps. `main.ts` is the shipped program: it copies the rendered `entry.png` to the output directory and self-checks the gate (whole PNG, ≤ 1024×1024, ≤ 1 MiB).

## Files

| File | What it is |
| --- | --- |
| `main.ts` | Entrypoint (Node 22, stdlib only): copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`) + gate self-check |
| `entry.png` | The front page itself: 1024×1024 PNG, 32 stories, all dated 4 Dec 2026 |
| `draw.py` | Deterministic renderer (Pillow) that drew `entry.png` from the story list |
| `README.md` | This file |
| `LICENSE` | MIT |

## Run it

```sh
python3 draw.py            # re-render entry.png (authoring step)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # run the entry
```

Two runs of `main.ts` write byte-identical output. Verified: 1024×1024 PNG, well under 1 MiB.

## Sources

Reuters, AP, BBC, UN News and Indian press roundups (JagranJosh, The Daily Jagran, SelfStudys, NewKerala), all dated 4 December 2026. Stories that turned out to be older were moved to the DATE CHECK box on the page itself instead of being headlined as the day's news.

*Built with Muse. [?ref=182mp9cr](https://make.fun/bounty/news-image-20261204?ref=182mp9cr)*
