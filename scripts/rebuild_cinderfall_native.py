#!/usr/bin/env python3
"""Extend Cinderfall using existing native metatiles, without allocating graphics."""
import json,struct,sys
from pathlib import Path
from collections import Counter,deque
root=Path(sys.argv[1])
lp=root/"data/layouts/layouts.json"
data=json.loads(lp.read_text())
layout=next(x for x in data["layouts"] if x["id"]=="LAYOUT_LITTLEROOT_TOWN")
assert (layout["width"],layout["height"])==(28,29)
p=root/"data/layouts/LittlerootTown/map.bin"
old=struct.unpack("<812H",p.read_bytes())
def walk(v): return not (v&0x0c00)
# Reuse the dominant existing walkable ground and impassable border.
ground=Counter(v for v in old if walk(v)).most_common(1)[0][0]
edge=Counter(v for v in old if not walk(v)).most_common(1)[0][0]
w,h=40,36
new=[edge]*(w*h)
for y in range(29):
    new[y*w:y*w+28]=old[y*28:(y+1)*28]
# Open a compact eastern garden, with irregular perimeter and a loop.
for y in range(5,28):
    inset=2 if y in (5,27) else 1 if y in (6,26) else 0
    for x in range(28+inset,38-inset):
        new[y*w+x]=ground
town=json.loads((root/"data/maps/LittlerootTown/map.json").read_text())
reserved={(e["x"],e["y"]) for key in ("warp_events","object_events","coord_events","bg_events") for e in town.get(key,[]) if "x" in e and "y" in e}
# Find a reachable approach without altering any event position.
def reachable():
    seen={(10,12)};q=deque(seen)
    while q:
        x,y=q.popleft()
        for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if 0<=a<w and 0<=b<h and (a,b) not in seen and walk(new[b*w+a]):
                seen.add((a,b));q.append((a,b))
    return seen
seen=reachable()
candidates=[(x,y) for x,y in seen if 18<=x<=26 and 8<=y<=24 and all((a,y) not in reserved for a in range(x+1,29))]
assert candidates,"No safe garden approach"
x,y=max(candidates,key=lambda v:(v[0],-abs(v[1]-15)))
for a in range(x+1,29): new[y*w+a]=ground
assert (30,y) in reachable()
assert all(new[b*w+a]==old[b*28+a] for a,b in reserved if 0<=a<28 and 0<=b<29)
# Native landscaping: reuse existing primary ground and blocked terrain
# patterns, with a clear looping path around three small planting islands.
primary_ground=Counter(v for v in old if walk(v) and (v&1023)<512)
primary_edge=Counter(v for v in old if not walk(v) and (v&1023)<512)
path_tile=next((v for v in primary_ground if v!=ground),ground)
rock_tile=next(iter(primary_edge),edge)
for yy in range(7,26):
    for xx in (30,35):
        if walk(new[yy*w+xx]): new[yy*w+xx]=path_tile
for yy in (7,15,25):
    for xx in range(30,36):
        if walk(new[yy*w+xx]): new[yy*w+xx]=path_tile
for cy in (10,19,23):
    for xx,yy in ((32,cy),(33,cy),(32,cy+1)):
        if yy!=y: new[yy*w+xx]=rock_tile
seen=reachable()
assert (30,y) in seen
assert all((30,yy) in seen for yy in range(7,26))
assert all((35,yy) in seen for yy in range(7,26))
layout.update(width=w,height=h)
p.write_bytes(struct.pack("<"+"H"*len(new),*new))
lp.write_text(json.dumps(data,indent=2)+"\n")
print("Native terrain extension:",w,h,"reachable tiles:",len(reachable()))
