# Evolve model history: motor and ESC ratings

> **Everything on this page is (unconfirmed).** It is desk research from
> reviews, retailer listings and forum posts, gathered 2026-12-22. None of it
> was measured on our board. No official Evolve source gives an ESC current
> rating for any model.

Why this matters: it tells us what our power board was probably designed to
handle. The board is the "Dual Motor Driver Board For Evolve Skateboards",
dated `20160404` ([overview](README.md)).

Read every wattage below as a **marketing figure, best taken as peak**.
Evolve published no continuous ratings.

## Single-motor boards

| Model | Years | Motor | Battery | ESC | Sources |
|---|---|---|---|---|---|
| Original Bamboo / Carbon (Pintail, Snubnose) | ~2013–2014 | 1 brushless, belt drive. Watts unknown | 36 V, 7 Ah (~252 Wh) | Unknown, probably in-house | [Gizmodo AU 2013](https://gizmodo.com/evolve-pintail-bamboo-lightning-review-go-go-gadget-sk-1445428060) |
| Bamboo, 2nd generation, single motor | ~2014–2015 | "350 W (700 W max)" | Unknown | Unknown | One retailer listing only ([Longboarder Labs](https://www.longboarderlabs.com/?p=122568)) |
| Bamboo ONE / Carbon ONE | Year conflicting (one retailer says 2018) | "2000 W" sensored outrunner, belt drive | ~36 V, 252 Wh | Unknown | [haveago.city](https://haveago.city/product/evolve-skateboardsbamboo-one/) |

## Dual-motor boards

| Model | Years | Motors | Battery | ESC | Sources |
|---|---|---|---|---|---|
| Bamboo GT / Carbon GT | ~2015–2016. Carbon GT decks are stamped 2016 | "2 × 1500 W = 3000 W". Motor size unknown (5065 is likely) | **10S**, 36 V nominal, 42 V full. Carbon GT 10S4P 10 Ah 360 Wh. Bamboo GT 6.5–7 Ah (sources conflict) | In-house, with anti-spark. Forum estimates: ~65 A total battery, ~30–37 A per motor, 80 A brief peaks. One rider measured an **absolute maximum of 40 A** from the battery | [Electrified Reviews](https://electrifiedreviews.com/evolve/skateboards/6-carbon-gt), [TechGearLab](https://www.techgearlab.com/reviews/cool-gadgets/electric-skateboard/evolve-gt-bamboo-street), [TechCrunch 2017](https://techcrunch.com/2017/02/07/evolves-gt-carbon-fiber-electric-skateboard-is-fast-but-far-from-the-best), [ESB thread](https://electric-skateboard.builders/t/i-found-out-how-evolve-hit-70-km-h/20090) |
| GTR Series 1 | ~2018 | 2 × 5065, "1500 W" each | 10S4P, 36 V, 14 Ah, 504 Wh | In-house, apparently the original design | [Evolve support](https://rideevolveuk.gorgias.help/en-US/articles/differences-124157), [Atomic EV](https://atomicev.co.nz/product/evolve-gtr-carbon/) |
| GTR Series 2 | ~2019 | 2 × 6368, "3000 W" each | 36 V, 14 Ah, 504 Wh | New in-house **E-FOC** controller | [Evolve support](https://rideevolveuk.gorgias.help/en-US/articles/differences-124157) |
| Stoke S1 / S2 | Unknown | 2 × 5065, "1500 W" each | Unknown | Unknown | [Evolve support](https://rideevolveuk.gorgias.help/en-US/articles/differences-124157) |
| Hadean | Unknown | 2 × 6368, "3000 W" each | **12S4P**, 43.2 V, 16 Ah, 691 Wh | E-FOC | [J&B Hi-Fi](https://solutions.jbhifi.com.au/evolve-hadean-bamboo-all-terrain) |
| Stoke X | Unknown | 2 × 6368, "3000 W" each | 12S2P. Evolve's own pages disagree on voltage and capacity | E-FOC | [help centre](https://usa-help.evolveskateboards.com/en-US/articles/stoke-x-series-273843), [product page](https://rideevolve.com/products/stoke-x) |

## What it suggests for our board (inference)

- **Source model:** most likely a **Bamboo GT or Carbon GT**, possibly an
  early GTR Series 1, which kept the original controller. The `20160404`
  date fits the GT era.
- **Design voltage: probably 10S (42 V full).** Every GT and GTR source says
  36 V. The 12S models came later and used the newer E-FOC controller. So the
  MOSFET Vds check before running at **12S (50.4 V full)** is important. The
  63 V caps and the 60 V LM2596HVS give some headroom, but they don't prove
  the MOSFETs have it.
- **Current: far below "3000 W".** From the forum figures, the stock ESC was
  limited to roughly 30–40 A per motor and ~40–65 A total from the battery.
  That is ~1.5–2.7 kW at 10S. Planning figure for the mower: about **30 A
  continuous across all 6 paralleled half-bridges** until the MOSFETs are
  identified and a staged load test has been run. That figure is our own
  conservative guess, not a rating.

## Not found

- Any official ESC amp rating
- GT-era motor size and KV
- Archived Evolve spec pages (web.archive.org could not be reached; check by hand)
- Exact years for GTR, Stoke and Hadean
