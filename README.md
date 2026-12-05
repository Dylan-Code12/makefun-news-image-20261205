# The World in One Day — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Dylan-Code12/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Dylan-Code12/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

A newspaper front page that sums up the world news of Saturday 5 December 2026 in a single 1024×1024 image — **30 verified stories across all 6 continents**, each with a concrete number or date.

The lead is the Sarov blast (5 killed at Russia's nuclear weapons research centre, no radiation), beside the Beirut grenade attack (3 soldiers wounded, 13 arrested). A flash ticker carries the day's four sharpest numbers — Bitcoin below $48,000 (−19% in 2 days), the UN's $2.8bn Horn of Africa appeal, Bolton's 6-month sentence, Beirut's 3 wounded — and a central world map with 18 numbered pins, tethered to 7 regional anchor cards, marks where the day happened: the Fort Hood firing-squad execution (first US Army execution in 65 years), Kyiv missiles (2 killed, 17 injured), TSMC's $365bn Arizona bet, and Russia's record 68,104 soldiers lost in November. Six continent columns then cover the rest — US jobs falling 6,000, Huang facing the House panel on 10 December, González back in Caracas after 2+ years in exile, Brazil shrinking 0.4%, 3 tankers hit by mines in Hormuz, Iraq's crowds in Tahrir Square, Tunisia's 23 drowned migrants, Kim's return from China, Hong Kong's 3 life sentences, India's 33% women's quota, the 41-move chess draw, Papua's 64 dead in riots, and New Zealand's $31.6M cocaine seizure.

Every fact in the image was verified against live reporting (AP, Reuters, BBC, Al Jazeera, WSJ, UN) on 5 December 2026.

`render.py` (Python + PIL, run locally) draws the page; `main.py` (Python 3.13, standard library only at the top level, no network) draws it fresh with `render.py` when PIL is available and otherwise copies the pre-rendered `entry.png` to `MAKEFUN_OUTPUT_DIR` (or `./output/entry.png`). Running the renderer twice produces byte-identical PNGs.

- Bounty: https://make.fun/bounty/news-image-20261205
- Referral: https://make.fun/r/th5rtzx4
