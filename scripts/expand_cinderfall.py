#!/usr/bin/env python3
"""Expand east and south without shifting existing events or north connection.
Prototype: new land is blocked until intentionally landscaped.
"""
import json,struct,sys
from pathlib import Path
root=Path(sys.argv[1])
layouts=root/"data/layouts/layouts.json"
data=json.loads(layouts.read_text())
layout=next(x for x in data["layouts"] if x["id"]=="LAYOUT_LITTLEROOT_TOWN")
w,h=layout["width"],layout["height"]
assert (w,h)==(28,29)
p=root/"data/layouts/LittlerootTown/map.bin"
old=struct.unpack("<812H",p.read_bytes())
# Select an existing impassable perimeter tile rather than inventing an ID.
edge=[old[y*w+w-1] for y in range(h) if old[y*w+w-1]&0x0c00]
assert edge
fill=max(set(edge),key=edge.count)
nw,nh=48,48
new=[fill]*(nw*nh)
for y in range(h):
    new[y*nw:y*nw+w]=old[y*w:(y+1)*w]
assert all(new[y*nw+x]==old[y*w+x] for y in range(h) for x in range(w))
layout.update(width=nw,height=nh)
p.write_bytes(struct.pack("<"+"H"*len(new),*new))
layouts.write_text(json.dumps(data,indent=2)+"\n")
print("Expanded Cinderfall layout prototype to 48x48; new terrain awaits landscaping")
