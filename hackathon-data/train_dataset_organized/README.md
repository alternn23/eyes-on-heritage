# Organized training dataset — Eyes on Heritage

Built from the organizers' `train_dataset/` (776 points, 5 sites) plus team-added points, all reviewed on the full
multi-year image timeline. The original `train_annotations.geojson` is not modified.

## Files
| File | What it is |
|---|---|
| `train_points_organized.geojson` | One feature per point (1158 points, 1153 usable). Verified change interval or stable window, class, weight, review notes. |
| `train_pairs.csv` | One row per (point, year1, year2) for **every** pair of usable years at that point whose label follows from the timeline (19045 rows). |

## What changed compared to the original annotations
* **`year` only gave one year (and was empty for 247 points).** Every point now has an explicit interval:
  change points → `year_before` → `year_after` (the last image before and the first image after the change, checked visually on all years);
  no-change points → `stable_from` → `stable_to` (the years over which the spot is verified stable).
* **All-pairs labels.** From the interval, every year pair is labelled:
  * pair spans the change interval → change class (`derivation=event`)
  * both years inside the stable window → `no_change` (`stable_window`)
  * both years before the change → `no_change` (`before_event`, weight ×0.5)
  * both years after a destruction / soil-sealing event, where later years were checked → `no_change` (`after_event`, weight ×0.4)
  * pairs that cut through a change interval or through an unlabelled transient event (e.g. Derna flood mud) are **left out**, never guessed.
  * `adjacent=1` marks consecutive usable images (the cleanest training pairs).
* **Unusable scenes excluded:** Derna 2024 (cloud), Marrakesh 2026 (haze), Agadez 2024 and 2018 (haze/blur), and locally cloudy patches in Aleppo 2021.
* **Black squares** are flagged as no-data and never used or reconstructed.

## Review of the organizers' points (776)
`review_status`: ok = confirmed (633) · fix = interval or class corrected (12) · u = plausible but unclear, weight ×0.5 (65) ·
conv = organizer convention kept but flagged (17) · ncwin = no_change only for part of the series (5) · x = no such change visible, not used (44).

## Soil sealing vs destruction (strict rules used)
* **destruction** = a building / built structure present before is gone after (collapse, demolition, flood). Also when a road is later built
  where houses stood — the building loss is the event; the later road is recorded as `second_event` (soil_sealing) where seen.
* **soil_sealing** = open, bare, green or rubble ground before → asphalt, concrete or paving after.
* **not soil sealing:** seasonal vegetation turning brown (Aleppo March 2018 / Feb 2020 grass), unpaved sand lanes (Agadez, Timbuktu),
  resurfacing of an already paved road, flood mud on gardens. Seasonal-vegetation spots were added as *hard no_change* examples.
* **Derna Sept-2023 flood:** 12 organizer points label gardens buried in flood mud as soil_sealing. Kept (organizer convention) but marked
  `review_status=conv`, `flag_definition`, weight ×0.5 — exclude them if you want the strict definition.

## Points used for training
| site | construction | destruction | soil_sealing | no_change | total |
|---|---|---|---|---|---|
| agadez-niger | 123 | 12 | 9 | 134 | 278 |
| aleppo-syria | 78 | 12 | 21 | 78 | 189 |
| derna-libya | 36 | 114 | 48 | 98 | 296 |
| marrakesh-morocco | 33 | 22 | 3 | 141 | 199 |
| timbuktu-mali | 62 | 11 | 9 | 109 | 191 |
| **all** | **332** | **171** | **90** | **560** | **1153** |

Sources: organizers 772, team-added 381 (visually labelled from the provided imagery only, no external data).

## Labelled image pairs (`train_pairs.csv`)
| site | construction | destruction | soil_sealing | no_change | total |
|---|---|---|---|---|---|
| agadez-niger | 1272 | 132 | 100 | 3659 | 5163 |
| aleppo-syria | 1615 | 244 | 370 | 3712 | 5941 |
| derna-libya | 91 | 255 | 153 | 367 | 866 |
| marrakesh-morocco | 311 | 192 | 18 | 3272 | 3793 |
| timbuktu-mali | 740 | 141 | 125 | 3576 | 4582 |
| **all** | **4029** | **964** | **766** | **14586** | **20345** |

Use `weight` (point reliability × derivation) as a sample weight, and split by **site / spatial cell, never by pair**: all pairs of one point
share the same location and must stay in the same fold.

## Round 4: model-guided search for missed changes
A model trained on all labels scored a 20 m grid over every site and year step; 488 of its strongest unlabelled candidates were
checked by eye on the full timeline. 80 were real changes and were added (52 destruction, mostly Derna flood damage and clearance;
25 construction; 3 soil sealing). The rest were shadows, roof glare or haze and were not labelled. Effect on the year-free metric
(3 seeds, top-2 + no-change threshold): S 0.510 → 0.534, M_out 0.442 → 0.479.

## v2: shortcut removal and annotator convention (train with `sample_weight`)
A review found four ways a model could cheat or drift from the test labels; all are handled in the files:

1. **Time-gap shortcut.** Change pairs were on average 4.4 years apart vs 2.7 for no_change, so "far apart = change" would be learnt.
   Every pair now has `gap_years`, `gap_bucket` (1/2/3/4+) and `season_offset_months`. `sample_weight` gives **the same class mix in every
   gap bucket** (weighted mean gap is now 2.6–2.9 years for every class). Feed `gap_years` and `season_offset_months` to the model as inputs:
   both are known at test time from the image dates.
2. **Uneven pairs per point** (1–45; Derna median 2, Aleppo 35). `sample_weight` starts from equal mass per point, but the later
   gap-bucket balancing changes it again: point mass ends up between 3.3 and 54.7, and rare-class points get *less* than no_change
   points (median 12 vs 20). **Do not rely on `sample_weight` alone.** Use a two-stage sampler: (a) pick a point with probability
   ∝ point `weight` / count(class, site); (b) pick 1–2 of its pairs ∝ `sample_weight` (keeps the gap balancing).
3. **Rare classes tied to one site.** `sample_weight` also balances sites inside each class (sqrt-dampened, ×1/3–×3): Derna's share of
   destruction mass drops from 62 % to 41 %, of soil sealing from 62 % to 51 %. Unverified labels are never boosted.
   Still use strong colour augmentation, and report the leave-Derna-out fold separately.
4. **Annotator convention.** The test sets are labelled by the same annotators, so the default weights follow *their* convention:
   * the 18 flood-mud = soil_sealing points are back at full weight;
   * the 44 organizer points I could not confirm (`review_status=x`) are back in training with their **original** label at weight 0.3
     (`derivation=organizer_label_unverified`).
   `weight_strict` / `sample_weight_strict` keep the strict-definition variant (conv ×0.5, x excluded) if you want to compare.

**Validation:** `cell_id` (250 m grid, 192 cells) for spatially blocked CV (the rubric's in-domain test uses withheld grid cells) and
`site` for leave-one-site-out (the out-of-domain proxy). Always also score on **`eval_original_776.csv`**: the organizers' 776 points with
their original labels, including the points I rejected. **Primary metric is year-free:** score every usable date pair of a point and
aggregate (top-2), exactly as at test time. The `eval_year1` → `eval_year2` pair **leaks the label through its length** (no_change
5.6 years vs about 1 year for change classes): report it only as a secondary "year-given" number, and never with a model that uses `gap_years`.
Never put pairs of the same point (or same cell) in both train and validation.

## Columns
`train_points_organized.geojson`: point_id, source, site, cell_id, class, class_original, year_original, review_status, use_for_training,
weight, weight_strict, year_before, year_after, date_before, date_after, stable_from, stable_to, second_event, flag_definition, usable_years,
review_note, conflict, verified_ok.
`train_pairs.csv`: point_id, site, cell_id, year1, year2, date1, date2, adjacent, gap_years, gap_bucket, season_offset_months, label,
derivation, point_class, source, weight, weight_strict, sample_weight, sample_weight_strict.
`eval_original_776.csv`: point_id, site, cell_id, lon, lat, label_original, year_original, eval_year1, eval_year2, reviewed_class,
reviewed_year_before, reviewed_year_after, review_status.
