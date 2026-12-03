# Eyes on Heritage — change detection at cultural heritage sites

Team VNU's work for the [Eyes on Heritage hackathon](https://source.coop/planet/heritage-hackathon-2026):
detecting construction, destruction and soil sealing at UNESCO sites from yearly Planet imagery
(Aleppo, Derna, Herat, Agadez, Marrakesh, Timbuktu).

## Layout

- `pipeline/` — numbered scripts that cache imagery, build candidate points, review sheets and the training dataset; `pipeline/model/` holds the feature, experiment and grid-scan scripts.
- `hackathon-data/train_dataset_organized/` — the organized training pairs and points, plus `eval_original_776.csv` for scoring on the original labels.
- `demo_app/` — the Heritage Change Explorer web app and the scripts that build its data.
- `aleppo-syria/`, `derna-libya/`, `herat-afghanistan/` — site AOIs, STAC catalogs, annotations and submissions.

## Data not in this repo

Imagery, image chips, caches and the organizers' raw training data are excluded (see `.gitignore`).
Download the imagery from [source.coop/planet/heritage-hackathon-2026](https://source.coop/planet/heritage-hackathon-2026)
and place each site's `planetscope/` and `skysat-pelican/` folders back in its site folder.

## License

Imagery © Planet Labs PBC, licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
