# Sunday 29 November 2026 — The World in One Day

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/saiyanmuse996/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/saiyanmuse996/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

make.fun news-image round `news-image-20261129` ($100, top 50 paid).

46 dated stories, 12 regions, 13 drawn scenes. Winner-formula broadsheet:
masthead + red ticker, 3 hero cards with illustrated scenes, 9 small cards,
numbers bar, region pills, UTC timeline, world map with 12 numbered pins,
"ALSO ON SUNDAY" 13–46, DATE CHECK box, OFFICIAL/CONFIRMED/REPORTED/CLAIM
legend. Every story verified against wire reporting on 2026-11-30; stories
that happened on Saturday are flagged in DATE CHECK, not passed off as Sunday.

## Files

- `gen.py` — the generator (PIL + Liberation Serif). Run `python3 gen.py`
  to render `entry.png`. Deterministic: no clock, no network, no randomness.
- `main.py` — entry point. Pure stdlib: copies `entry.png` to
  `/output/entry.png` (the grader image has no PIL).
- `entry.png` — the rendered 1024x1024 image (<= 1 MiB).
- `LiberationSerif-*.ttf` — fonts (SIL OFL).
- `.makefun/owner.json` — repo-ownership proof (wallet).

## Verification

Render twice and compare bytes:

    python3 gen.py && md5sum entry.png
    python3 gen.py && md5sum entry.png
