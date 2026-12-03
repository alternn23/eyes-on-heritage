# Herat, Afghanistan

Part of [Eyes on Heritage — Planet imagery of cultural heritage sites](https://source.coop/planet/heritage-hackathon-2026) ([root README](../README.md)).

The old city of Herat, on Afghanistan's UNESCO Tentative List, contains the Citadel (Qala Ikhtiyaruddin), the Friday Mosque (Masjid-i Jami) and, to the north, the Musalla complex with its Timurid minarets and the Gawhar Shad mausoleum. A sequence of strong earthquakes struck Herat province in October 2023.

This folder holds a **yearly time series clipped to the site AOI** (4.78 km², [`aoi.geojson`](./aoi.geojson)),
January 2017 to February 2026:

- **6 SkySat/Pelican scenes** (very high resolution, ~0.5–1.6 m), one per year where available —
  **gap years with no SkySat or Pelican coverage of the AOI: 2017, 2019, 2025, 2026**
- **10 PlanetScope scenes** (~3–4 m), one per year, every year

Total size: 796 MB.

## SkySat / Pelican yearly series — [`skysat-pelican/`](./skysat-pelican/)

| Year | Sensor | Scene ID | Acquired | GSD | Clear | Off-nadir | AOI cover | Size | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 2018 | SkySat | [`20180928_063509_ssc2_u0006`](./skysat-pelican/2018/20180928_063509_ssc2_u0006/) | 2018-09-28 | 1.42 m | 88% | 38.4° | 100% | 116 MB | Only option that year: 1.42 m GSD, 38° off-nadir |
| 2020 | SkySat | [`20200817_092022_ssc6_u0001`](./skysat-pelican/2020/20200817_092022_ssc6_u0001/) | 2020-08-17 | 0.67 m | 99% | 7° | 100% | 138 MB |  |
| 2021 | SkySat | [`20210814_080831_ssc18_u0001`](./skysat-pelican/2021/20210814_080831_ssc18_u0001/) | 2021-08-14 | 0.59 m | 100% | 13.3° | 100% | 129 MB |  |
| 2022 | SkySat | [`20220819_060315_ssc4_u0001`](./skysat-pelican/2022/20220819_060315_ssc4_u0001/) | 2022-08-19 | 0.68 m | 100% | 12.3° | 100% | 125 MB |  |
| 2023 | SkySat | [`20230903_100549_ssc7_u0001`](./skysat-pelican/2023/20230903_100549_ssc7_u0001/) | 2023-09-03 | 0.71 m | 100% | 17.9° | 100% | 130 MB |  |
| 2024 | SkySat | [`20240105_063027_ssc15_u0001`](./skysat-pelican/2024/20240105_063027_ssc15_u0001/) | 2024-01-05 | 0.67 m | 100% | 18.2° | 81% | 106 MB | 0%-clear full-cover collects replaced by 100%-clear collect at 81% AOI cover Covers 81% of the AOI. |

## PlanetScope yearly series — [`planetscope/`](./planetscope/)

| Year | Sensor | Scene ID | Acquired | GSD | Clear | Off-nadir | AOI cover | Size | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 2017 | PlanetScope | [`20170830_055130_0f43`](./planetscope/2017/20170830_055130_0f43/) | 2017-08-30 | 4 m | 100% | 0.4° | 100% | 5 MB |  |
| 2018 | PlanetScope | [`20180816_060040_1051`](./planetscope/2018/20180816_060040_1051/) | 2018-08-16 | 3.6 m | 100% | 0.1° | 100% | 5 MB |  |
| 2019 | PlanetScope | [`20190807_064038_31_1062`](./planetscope/2019/20190807_064038_31_1062/) | 2019-08-07 | 4 m | 100% | 1° | 100% | 5 MB |  |
| 2020 | PlanetScope | [`20200808_054919_04_2277`](./planetscope/2020/20200808_054919_04_2277/) | 2020-08-08 | 3.9 m | 100% | 2° | 100% | 5 MB |  |
| 2021 | PlanetScope | [`20210805_054637_65_2439`](./planetscope/2021/20210805_054637_65_2439/) | 2021-08-05 | 4.1 m | 100% | 0.1° | 100% | 6 MB |  |
| 2022 | PlanetScope | [`20220831_062141_32_227b`](./planetscope/2022/20220831_062141_32_227b/) | 2022-08-31 | 4 m | 100% | 0.1° | 100% | 5 MB |  |
| 2023 | PlanetScope | [`20230811_054335_52_24c1`](./planetscope/2023/20230811_054335_52_24c1/) | 2023-08-11 | 3.8 m | 100% | 0.8° | 100% | 6 MB |  |
| 2024 | PlanetScope | [`20240811_055547_89_24c5`](./planetscope/2024/20240811_055547_89_24c5/) | 2024-08-11 | 3.7 m | 100% | 0.2° | 100% | 6 MB |  |
| 2025 | PlanetScope | [`20250825_071352_70_24cb`](./planetscope/2025/20250825_071352_70_24cb/) | 2025-08-25 | 3.3 m | 100% | 0.4° | 100% | 6 MB |  |
| 2026 | PlanetScope | [`20260222_070454_70_2538`](./planetscope/2026/20260222_070454_70_2538/) | 2026-02-22 | 3.7 m | 100% | 0.6° | 100% | 5 MB |  |

*2026 covers 1 January – 1 March only. Clear is the `clear_percent` in the Planet metadata delivered with each
scene; for clipped scenes it can differ from the archive value for the full collect, and it can understate
usable ground in shadow or at low sun.
AOI cover is the share of the AOI inside the scene footprint. SkySat/Pelican scenes were chosen for clear
sky, low off-nadir angle and fine GSD; PlanetScope scenes for clear sky and a consistent time of year.*

## Layout

```
herat-afghanistan/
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
