"""Export imagery + grid predictions for the Change Explorer interface.
Writes demo_app/data/<site>.json, demo_app/img/<site>_<year>.jpg (1 m overview) and
demo_app/img/crops_<site>_<y1>_<y2>_{a,b}.jpg (0.5 m close-ups of the top flags, 8x8 sprite)."""
import json, base64, numpy as np, pandas as pd
from PIL import Image
from rasterio.warp import transform as warp
H = '/Users/Mitchell Joshua Hong/Downloads/heritage'; C = f'{H}/pipeline/cache'; OUT = f'{H}/demo_app'
BAD = {('derna-libya', 2024): 'cloud', ('marrakesh-morocco', 2026): 'haze', ('agadez-niger', 2024): 'haze',
       ('agadez-niger', 2018): 'haze', ('aleppo-syria', 2021): 'cloud'}
NAMES = {'aleppo-syria': ('Aleppo', 'Syria'), 'agadez-niger': ('Agadez', 'Niger'), 'derna-libya': ('Derna', 'Libya'),
         'marrakesh-morocco': ('Marrakesh', 'Morocco'), 'timbuktu-mali': ('Timbuktu', 'Mali')}
TOP, CROP, SPR = 64, 128, 8
meta = json.load(open(f'{C}/meta.json')); G = pd.read_parquet(f'{H}/pipeline/model/grid_preds.parquet')
PC = ['p_construction', 'p_destruction', 'p_soil_sealing', 'p_no_change']
for s, m in meta.items():
    g = G[G.site == s]
    cells = g[['row', 'col']].drop_duplicates().sort_values(['row', 'col']).reset_index(drop=True)
    idx = {(r, c): i for i, (r, c) in enumerate(zip(cells.row, cells.col))}
    t = m['transform']; xs = t[2] + t[0] * (cells.col + 0.5); ys = t[5] + t[4] * (cells.row + 0.5)
    lon, lat = warp(m['crs'], 'EPSG:4326', xs.tolist(), ys.tolist())
    imgs = {}
    for y in [d['year'] for d in m['years']]:
        a = np.load(f'{C}/{s}/{y}.npy', mmap_mode='r'); imgs[y] = a
        im = Image.fromarray(np.ascontiguousarray(a.transpose(1, 2, 0)))
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(f'{OUT}/img/{s}_{y}.jpg', quality=78, optimize=True, progressive=True)
    # quality check: share of valid (not hidden / not outside the scene) pixels in the 96 px (48 m) patch, per year
    R, Cc = cells.row.values, cells.col.values
    vfrac = {}
    for y in imgs:
        v = np.load(f'{C}/{s}/{y}_valid.npy').astype(np.int32); ii_ = np.zeros((v.shape[0] + 1, v.shape[1] + 1), np.int64)
        ii_[1:, 1:] = v.cumsum(0).cumsum(1)
        r0, r1 = np.clip(R - 48, 0, v.shape[0]), np.clip(R + 48, 0, v.shape[0]); c0, c1 = np.clip(Cc - 48, 0, v.shape[1]), np.clip(Cc + 48, 0, v.shape[1])
        vfrac[y] = (ii_[r1, c1] - ii_[r0, c1] - ii_[r1, c0] + ii_[r0, c0]) / (96.0 * 96.0)
    pairs = []
    for (y1, y2), gp in g.groupby(['y1', 'y2']):
        P = np.full((len(cells), 4), 255, np.uint8); P[:, :3] = 0          # cells without a score = no change
        ii = np.array([idx[(r, c)] for r, c in zip(gp.row, gp.col)])
        P[ii] = np.clip(np.rint(gp[PC].values * 255), 0, 255).astype(np.uint8)
        skip = (vfrac[y1] < 0.98) | (vfrac[y2] < 0.98)                      # patch touches a hidden area or the scene edge
        P[skip] = (0, 0, 0, 255)
        pc = 1 - P[:, 3] / 255.0; top = np.argsort(-pc)[:TOP]
        for side, y in (('a', y1), ('b', y2)):
            a = imgs[y]; sheet = Image.new('RGB', (SPR * CROP, SPR * CROP))
            for k, i in enumerate(top):
                r, c = int(cells.row[i]), int(cells.col[i]); h = CROP // 2
                patch = np.zeros((3, CROP, CROP), np.uint8)
                r0, r1, c0, c1 = max(r - h, 0), min(r + h, a.shape[1]), max(c - h, 0), min(c + h, a.shape[2])
                patch[:, r0 - (r - h):r1 - (r - h), c0 - (c - h):c1 - (c - h)] = a[:, r0:r1, c0:c1]
                sheet.paste(Image.fromarray(patch.transpose(1, 2, 0)), ((k % SPR) * CROP, (k // SPR) * CROP))
            sheet.save(f'{OUT}/img/crops_{s}_{y1}_{y2}_{side}.jpg', quality=82, optimize=True)
        pairs.append(dict(y1=int(y1), y2=int(y2), p=base64.b64encode(P.tobytes()).decode(), top=[int(i) for i in top], skipped=int(skip.sum())))
    H_, W_ = m['shape']
    site = dict(id=s, name=NAMES[s][0], country=NAMES[s][1], crs=m['crs'], transform=t, shape=[H_, W_],
                overview_scale=2, dates=[dict(year=d['year'], date=d['date'], usable=(s, d['year']) not in BAD,
                                              reason=BAD.get((s, d['year']))) for d in m['years']],
                cells=dict(row=cells.row.astype(int).tolist(), col=cells.col.astype(int).tolist(),
                           lon=[round(v, 6) for v in lon], lat=[round(v, 6) for v in lat]),
                cell_m=20, crop=dict(px=CROP, per_row=SPR, metres=CROP * 0.5), pairs=pairs)
    json.dump(site, open(f'{OUT}/data/{s}.json', 'w'), separators=(',', ':'))
    print(s, 'cells', len(cells), 'pairs', len(pairs), flush=True)
