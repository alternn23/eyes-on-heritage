# Aleppo, Syria

Part of [Eyes on Heritage — Planet imagery of cultural heritage sites](https://source.coop/planet/heritage-hackathon-2026) ([root README](../README.md)).

The Ancient City of Aleppo, inscribed on the UNESCO World Heritage List in 1986, includes the Citadel, the Great Mosque and the covered souqs, much of which was heavily damaged during the Syrian conflict.

This folder holds a **yearly time series clipped to the site AOI** (5.16 km², [`aoi.geojson`](./aoi.geojson)),
January 2017 to February 2026:

- **10 SkySat/Pelican scenes** (very high resolution, ~0.5–1.6 m), one per year where available —
  **gap years with no SkySat or Pelican coverage of the AOI: none**
- **10 PlanetScope scenes** (~3–4 m), one per year, every year

Total size: 1.4 GB.

## SkySat / Pelican yearly series — [`skysat-pelican/`](./skysat-pelican/)

| Year | Sensor | Scene ID | Acquired | GSD | Clear | Off-nadir | AOI cover | Size | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 2017 | SkySat | [`20170814_075320_ssc1_u0001`](./skysat-pelican/2017/20170814_075320_ssc1_u0001/) | 2017-08-14 | 0.74 m | 98% | 7.3° | 100% | 138 MB |  |
| 2018 | SkySat | [`20180306_105253_ssc10_u0001`](./skysat-pelican/2018/20180306_105253_ssc10_u0001/) | 2018-03-06 | 0.84 m | 92% | 22.4° | 100% | 136 MB |  |
| 2019 | SkySat | [`20191120_110122_ssc8_u0001`](./skysat-pelican/2019/20191120_110122_ssc8_u0001/) | 2019-11-20 | 0.73 m | 100% | 4.1° | 100% | 142 MB |  |
| 2020 | SkySat | [`20200226_111642_ssc6_u0001`](./skysat-pelican/2020/20200226_111642_ssc6_u0001/) | 2020-02-26 | 0.89 m | 99% | 31.1° | 100% | 139 MB |  |
| 2021 | SkySat | [`20211209_074340_ssc4_u0001`](./skysat-pelican/2021/20211209_074340_ssc4_u0001/) | 2021-12-09 | 0.79 m | 53% | 26.9° | 100% | 99 MB | Only full-coverage collect that year; about a third of the AOI under broken cloud |
| 2022 | SkySat | [`20220813_113154_ssc6_u0006`](./skysat-pelican/2022/20220813_113154_ssc6_u0006/) | 2022-08-13 | 0.74 m | 100% | 20.9° | 100% | 151 MB |  |
| 2023 | SkySat | [`20230820_071220_ssc2_u0001`](./skysat-pelican/2023/20230820_071220_ssc2_u0001/) | 2023-08-20 | 0.66 m | 97% | 5.4° | 100% | 155 MB |  |
| 2024 | SkySat | [`20240516_114601_ssc9_u0001`](./skysat-pelican/2024/20240516_114601_ssc9_u0001/) | 2024-05-16 | 0.69 m | 100% | 8.8° | 100% | 157 MB |  |
| 2025 | SkySat | [`20251213_121743_ssc6_u0001`](./skysat-pelican/2025/20251213_121743_ssc6_u0001/) | 2025-12-13 | 0.69 m | 100% | 4.5° | 100% | 135 MB |  |
| 2026 | SkySat | [`20260119_121946_ssc10_u0001`](./skysat-pelican/2026/20260119_121946_ssc10_u0001/) | 2026-01-19 | 0.86 m | 99% | 27.9° | 100% | 121 MB |  |

## PlanetScope yearly series — [`planetscope/`](./planetscope/)

| Year | Sensor | Scene ID | Acquired | GSD | Clear | Off-nadir | AOI cover | Size | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 2017 | PlanetScope | [`20170814_083324_1053`](./planetscope/2017/20170814_083324_1053/) | 2017-08-14 | 3.7 m | 100% | 0.3° | 100% | 5 MB |  |
| 2018 | PlanetScope | [`20180813_073953_104a`](./planetscope/2018/20180813_073953_104a/) | 2018-08-13 | 3.6 m | 100% | 0.1° | 100% | 6 MB |  |
| 2019 | PlanetScope | [`20190806_082113_31_1069`](./planetscope/2019/20190806_082113_31_1069/) | 2019-08-06 | 4 m | 100% | 3.1° | 100% | 6 MB |  |
| 2020 | PlanetScope | [`20200818_073254_08_2277`](./planetscope/2020/20200818_073254_08_2277/) | 2020-08-18 | 3.9 m | 100% | 1° | 100% | 6 MB |  |
| 2021 | PlanetScope | [`20210820_081723_88_2426`](./planetscope/2021/20210820_081723_88_2426/) | 2021-08-20 | 4 m | 100% | 0.1° | 100% | 6 MB |  |
| 2022 | PlanetScope | [`20220815_075251_44_249c`](./planetscope/2022/20220815_075251_44_249c/) | 2022-08-15 | 4 m | 100% | 0.1° | 100% | 6 MB |  |
| 2023 | PlanetScope | [`20230826_080342_57_2477`](./planetscope/2023/20230826_080342_57_2477/) | 2023-08-26 | 3.7 m | 100% | 0.8° | 100% | 6 MB |  |
| 2024 | PlanetScope | [`20240817_082544_75_24e6`](./planetscope/2024/20240817_082544_75_24e6/) | 2024-08-17 | 3.9 m | 100% | 0.2° | 100% | 6 MB |  |
| 2025 | PlanetScope | [`20250730_084038_71_24e5`](./planetscope/2025/20250730_084038_71_24e5/) | 2025-07-30 | 3.6 m | 100% | 0.1° | 100% | 6 MB |  |
| 2026 | PlanetScope | [`20260221_091009_70_24ed`](./planetscope/2026/20260221_091009_70_24ed/) | 2026-02-21 | 3.2 m | 100% | 2.2° | 100% | 6 MB |  |

*2026 covers 1 January – 1 March only. Clear is the `clear_percent` in the Planet metadata delivered with each
scene; for clipped scenes it can differ from the archive value for the full collect, and it can understate
usable ground in shadow or at low sun.
AOI cover is the share of the AOI inside the scene footprint. SkySat/Pelican scenes were chosen for clear
sky, low off-nadir angle and fine GSD; PlanetScope scenes for clear sky and a consistent time of year.*

## Layout

```
aleppo-syria/
  README.md  catalog.json  aoi.geojson
  skysat-pelican/
    catalog.json
    <year>/<scene-id>/       <scene-id>.json (STAC item), *_clip.tif, *_metadata.json
  planetscope/
    catalog.json
    <year>/<scene-id>/       <scene-id>.json (STAC item), *_clip.tif, *_metadata.json(.xml)
```

## Products

- **SkySat:** `visual` (RGB, 8-bit), `pansharpened` (blue, green, red, NIR; 16-bit), `pansharpened_udm2` (8-band usable data mask), `pansharpened_udm` (legacy 1-band mask), `metadata.json`
- **PlanetScope:** `3B_Visual` (RGB, 8-bit), `3B_AnalyticMS_SR` (surface reflectance: blue, green, red, NIR; 16-bit, scaled ×10000), `3B_udm2` (8-band usable data mask), `3B_AnalyticMS_metadata.xml`, `metadata.json`

All files are clipped to the AOI (`_clip` in the file name). Rasters are tiled GeoTIFFs in UTM (WGS 84); they are
small enough (a few MB to ~200 MB) to download whole.

## License

Imagery © Planet Labs PBC, licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) — free to share and adapt for **non-commercial** purposes with attribution.

Suggested attribution: *Contains imagery © Planet Labs PBC, licensed under CC BY-NC 4.0.*
