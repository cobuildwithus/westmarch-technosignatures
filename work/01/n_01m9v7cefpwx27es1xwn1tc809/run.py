import csv
import gzip
import json
import re
from collections import defaultdict
from itertools import product
from math import cos, sin, radians, floor, dist
from pathlib import Path

files = json.loads(Path('/inputs/manifest.json').read_text())
targets, stars = [Path(f['path']) for f in sorted(files, key=lambda f: f['canonicalId'])]
labels = [json.loads(line)['target'] for line in targets.read_text().splitlines()]
ids = [int(m[1]) for name in labels if (m := re.fullmatch(r'HIP_?(\d+)', name))]
matches = {i: [] for i in ids}
with gzip.open(stars, 'rt') as stream:
    for row in csv.DictReader(stream):
        if row['hip'] and (i := int(row['hip'])) in matches:
            matches[i].append(row)

missing, ambiguous, invalid = [], [], []
coords = defaultdict(list)
for i, rows in matches.items():
    if not rows:
        missing.append(i)
    elif len(rows) > 1:
        ambiguous.append(i)
    else:
        row = rows[0]
        a, b = float(row['ra'] or 'nan'), float(row['dec'] or 'nan')
        if 0 <= a < 24 and -90 <= b <= 90:
            coords[radians(a * 15), radians(b)].append(i)
        else:
            invalid.append(i)

# The chord of a 60 arcsecond arc fits within one grid step on each axis.
def cell(p):
    return tuple(floor(x / radians(1/60)) for x in p)

grid = defaultdict(list)
positions = {}
for key in coords:
    a, b = key
    p = cos(a)*cos(b), sin(a)*cos(b), sin(b)
    positions[key] = p
    grid[cell(p)].append((key, p))

def neighbors(q, key):
    x, y, z = cell(q)
    for dx, dy, dz in product((-1, 0, 1), repeat=3):
        for other, p in grid.get((x+dx, y+dy, z+dz), ()):
            if other != key:
                yield dist(q, p), other

def hits(offset, bearing):
    counts = [0, 0, 0]
    t = radians(offset / 60)
    for key, p in positions.items():
        a, b = key
        east = -sin(a), cos(a), 0
        north = -cos(a)*sin(b), -sin(a)*sin(b), cos(b)
        direction = (north, east, north, east)[bearing]
        sign = 1 if bearing < 2 else -1
        q = tuple(x*cos(t) + sign*y*sin(t) for x, y in zip(p, direction))
        nearest = min((d for d, _ in neighbors(q, key)), default=2)
        for k, radius in enumerate((10, 30, 60)):
            counts[k] += nearest <= 2*sin(radians(radius/3600)/2)
    return counts

observed = hits(0, 0)
controls = {s: [hits(s, j) for j in range(4)] for s in (5, 10, 20)}
result = dict(rows=len(labels), excluded_labels=len(labels)-len(ids),
              repeated_ids=len(ids)-len(matches), unmatched=missing,
              ambiguous=ambiguous, invalid=invalid, positions=len(coords),
              coincident_ids=[v for v in coords.values() if len(v)>1],
              radii_arcsec=[10, 30, 60], observed=observed,
              directions=['N','E','S','W'], controls_by_arcmin=controls,
              excess_positions=observed[1]-sum(c[1] for c in controls[10])/4)
Path('/out/result.json').write_text(json.dumps(result, indent=2))

# Cross-check with a declination sweep and the haversine formula.
from math import asin, degrees, sqrt

pairs = []
ordered = sorted(coords, key=lambda k: k[1])
for j, (a, b) in enumerate(ordered):
    for k in range(j+1, len(ordered)):
        c, d = ordered[k]
        if d-b > radians(60/3600):
            break
        h = sin((d-b)/2)**2 + cos(b)*cos(d)*sin((c-a)/2)**2
        arcsec = degrees(2*asin(sqrt(h))) * 3600
        if arcsec <= 60:
            pairs.append((coords[a,b][0], coords[c,d][0], arcsec))
for r, n in zip((10, 30, 60), observed):
    assert len({i for a,b,s in pairs if s <= r for i in (a,b)}) == n
with Path('/out/pairs.csv').open('w') as stream:
    stream.write('hip1,hip2,separation_arcsec\n')
    for a,b,s in sorted(pairs):
        stream.write(f'{a},{b},{s:.4f}\n')
