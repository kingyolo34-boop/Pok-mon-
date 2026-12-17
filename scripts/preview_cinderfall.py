#!/usr/bin/env python3
"""Render the actual compiled-source town metatiles for visual review."""
import json, struct, sys
from pathlib import Path
from PIL import Image
root=Path(sys.argv[1])
out=Path(sys.argv[2])
layout=next(x for x in json.loads((root/"data/layouts/layouts.json").read_text())["layouts"] if x["id"]=="LAYOUT_LITTLEROOT_TOWN")
w,h=layout["width"],layout["height"]
cells=struct.unpack("<"+"H"*(w*h),(root/"data/layouts/LittlerootTown/map.bin").read_bytes())
primary=root/"data/tilesets/primary/general"
secondary=root/"data/tilesets/secondary/petalburg"
def palette(path):
    lines=path.read_text().splitlines()
    return [tuple(map(int,line.split())) for line in lines[3:19]]
palettes=[palette((primary if n<6 else secondary)/"palettes"/f"{n:02}.pal") for n in range(13)]
tiles=[Image.open(p/"tiles.png").convert("P") for p in (primary,secondary)]
meta=[struct.unpack("<"+"H"*(len(b)//2),b) for b in [(p/"metatiles.bin").read_bytes() for p in (primary,secondary)]]
canvas=Image.new("RGB",(w*16,h*16))
for pos,cell in enumerate(cells):
    mid=cell&1023
    bank=int(mid>=512)
    mid-=512*bank
    entries=meta[bank][mid*8:mid*8+8]
    assert len(entries)==8, (pos,mid)
    for i,entry in enumerate(entries):
        tile=entry&1023
        tb=int(tile>=512)
        tile-=512*tb
        image=tiles[tb]
        cols=image.width//8
        tx,ty=(tile%cols)*8,(tile//cols)*8
        assert ty+8<=image.height,(pos,tile)
        p=palettes[entry>>12]
        for y in range(8):
            for x in range(8):
                c=image.getpixel((tx+(7-x if entry&1024 else x),ty+(7-y if entry&2048 else y)))
                if i>=4 and c==0: continue
                canvas.putpixel(((pos%w)*16+(i%2)*8+x,(pos//w)*16+((i%4)//2)*8+y),p[c])
out.parent.mkdir(parents=True,exist_ok=True)
canvas.resize((w*32,h*32),Image.Resampling.NEAREST).save(out)
print("Rendered",out)
