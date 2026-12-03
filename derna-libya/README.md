# Derna, Libya

Part of [Eyes on Heritage — Planet imagery of cultural heritage sites](https://source.coop/planet/heritage-hackathon-2026) ([root README](../README.md)).

Derna is a historic coastal city in eastern Libya, with an old town (medina) on the mouth of Wadi Derna. On 10–11 September 2023, Storm Daniel caused the collapse of two dams upstream, and the resulting flood swept through the centre of the city along the wadi.

This folder holds a **yearly time series clipped to the site AOI** (2.04 km², [`aoi.geojson`](./aoi.geojson)),
January 2017 to February 2026:

- **5 SkySat/Pelican scenes** (very high resolution, ~0.5–1.6 m), one per year where available —
  **gap years with no SkySat or Pelican coverage of the AOI: 2017, 2018, 2019, 2020, 2026**
- **10 PlanetScope scenes** (~3–4 m), one per year, every year

Total size: 266 MB.

## SkySat / Pelican yearly series — [`skysat-pelican/`](./skysat-pelican/)

| Year | Sensor | Scene ID | Acquired | GSD | Clear | Off-nadir | AOI cover | Size | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 2021 | SkySat | [`20210629_085427_ssc3_u0001`](./skysat-pelican/2021/20210629_085427_ssc3_u0001/) | 2021-06-29 | 0.65 m | 97% | 1° | 100% | 55 MB |  |
| 2022 | SkySat | [`20220430_083957_ssc2_u0001`](./skysat-pelican/2022/20220430_083957_ssc2_u0001/) | 2022-04-30 | 0.79 m | 100% | 27.1° | 100% | 48 MB |  |
| 2023 | SkySat | [`20230914_080110_ssc2_u0001`](./skysat-pelican/2023/20230914_080110_ssc2_u0001/) | 2023-09-14 | 0.83 m | 100% | 28.8° | 100% | 54 MB |  |
| 2024 | SkySat | [`20240226_123821_ssc7_u0004`](./skysat-pelican/2024/20240226_123821_ssc7_u0004/) | 2024-02-26 | 0.78 m | 39% | 21.7° | 100% | 36 MB | Only full-coverage collect that year; cloud over the southern (old town) half of the AOI |
| 2025 | SkySat | [`20250723_131543_ssc6_u0001`](./skysat-pelican/2025/20250723_131543_ssc6_u0001/) | 2025-07-23 | 0.83 m | 99% | 24.4° | 100% | 49 MB |  |

## PlanetScope yearly series — [`planetscope/`](./planetscope/)

| Year | Sensor | Scene ID | Acquired | GSD | Clear | Off-nadir | AOI cover | Size | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 2017 | PlanetScope | [`20170616_082413_102a`](./planetscope/2017/20170616_082413_102a/) | 2017-06-16 | 3.9 m | ~100%* | 0.1° | 100% | 2 MB |  |
| 2018 | PlanetScope | [`20180703_084105_0f52`](./planetscope/2018/20180703_084105_0f52/) | 2018-07-03 | 3.9 m | 100% | 0.1° | 100% | 2 MB |  |
| 2019 | PlanetScope | [`20190615_092457_53_106d`](./planetscope/2019/20190615_092457_53_106d/) | 2019-06-15 | 3.8 m | 100% | 2.1° | 100% | 2 MB |  |
| 2020 | PlanetScope | [`20200618_082648_26_2277`](./planetscope/2020/20200618_082648_26_2277/) | 2020-06-18 | 3.9 m | 100% | 1° | 100% | 2 MB |  |
| 2021 | PlanetScope | [`20210621_091349_81_240c`](./planetscope/2021/20210621_091349_81_240c/) | 2021-06-21 | 4 m | 100% | 1° | 100% | 2 MB |  |
| 2022 | PlanetScope | [`20220701_085016_15_2475`](./planetscope/2022/20220701_085016_15_2475/) | 2022-07-01 | 4.1 m | 100% | 3° | 100% | 2 MB |  |
| 2023 | PlanetScope | [`20230623_085623_83_249e`](./planetscope/2023/20230623_085623_83_249e/) | 2023-06-23 | 3.7 m | 100% | 0.7° | 100% | 2 MB |  |
| 2024 | PlanetScope | [`20240621_084427_51_2429`](./planetscope/2024/20240621_084427_51_2429/) | 2024-06-21 | 3.2 m | 100% | 2.9° | 100% | 2 MB |  |
| 2025 | PlanetScope | [`20250707_093933_50_24fb`](./planetscope/2025/20250707_093933_50_24fb/) | 2025-07-07 | 3.6 m | 100% | 1° | 100% | 2 MB |  |
| 2026 | PlanetScope | [`20260219_094640_56_24da`](./planetscope/2026/20260219_094640_56_24da/) | 2026-02-19 | 3.5 m | 100% | 3.7° | 100% | 2 MB |  |

*2026 covers 1 January – 1 March only. Clear is the `clear_percent` in the Planet metadata delivered with each
scene; for clipped scenes it can differ from the archive value for the full collect, and it can understate
usable ground in shadow or at low sun. Values marked * are derived from cloud cover for older scenes without a clear estimate.
AOI cover is the share of the AOI inside the scene footprint. SkySat/Pelican scenes were chosen for clear
sky, low off-nadir angle and fine GSD; PlanetScope scenes for clear sky and a consistent time of year.*

## Layout

```
derna-libya/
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
