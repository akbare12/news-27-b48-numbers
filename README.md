# Friday 27 November 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/akbare12/news-27-b48-numbers/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/akbare12/news-27-b48-numbers/reward.svg)](https://make.fun/bounty/news-image-20261127)

One front page summing up Friday 27 November 2026: 38 stories across 6 regions, all drawn, all dated.

## The day

- **155 drones** hit Ukraine overnight — 83 jet-powered Shaheds, 110 shot down, 27 sites hit, 1 killed in Zaporizhzhia; energy and rail struck in 9 regions.
- **EU summit ends with no deal** — the 2028–2034 budget and the €45bn Ukraine loan stall in Brussels after 12+ hours; 24 of 27 backed the loan.
- **New Zealand hung 65–65** — official count gives both blocs 65 of 130 seats; no bloc reaches 66, so Opportunity (7) decides who governs.

Also inside: Hormuz tension with Brent at $97.71, China stocks up 4.2%, the Houthi strike on Jazan (26 Nov), Gaza (26 Nov), the US Thanksgiving storm, Ebola in Congo past 12,000 cases, the Mecca defence pact, a mystery drone over Latvia, and 23 more dated briefs — plus a map with numbered pins and a DATE CHECK box listing the stories deliberately left out because they happened on other days. The UTC strip carries only the one verified time of the day: the NZ official count at 01:00 UTC.

## How it is built

- `gen.py` (PIL, build time) draws `entry.png` — 1024×1024, one newspaper front page: giant serif date, six-number strip, region bar, the day in UTC, three illustrated heroes, twelve illustrated cards, a dotted world map, a numbered ALSO list, a red-bordered DATE CHECK box, and a HOW SURE legend.
- `main.py` (Python standard library only) copies `entry.png` to `MAKEFUN_OUTPUT_DIR/entry.png`.

## Licence

MIT — see `LICENSE`.
