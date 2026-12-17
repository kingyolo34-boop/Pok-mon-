#!/usr/bin/env python3
import sys,struct,subprocess,tempfile,json
from pathlib import Path
from PIL import Image
root=Path(sys.argv[1]).resolve()
base=Path(__file__).resolve().parent
tileset=root/"data/tilesets/secondary/petalburg"
mapfile=root/"data/layouts/LittlerootTown/map.bin"
cells=list(struct.unpack("<812H",mapfile.read_bytes()))
meta_path=tileset/"metatiles.bin"
meta=bytearray(meta_path.read_bytes())
attrs_path=tileset/"metatile_attributes.bin"
attrs=bytearray(attrs_path.read_bytes())
assert len(meta)%16==0
count=len(meta)//16
assert count and len(attrs)%count==0
stride=len(attrs)//count
assert count+64<=512
# Allocate unused hardware tiles after existing image data.
tilepath=tileset/"tiles.png"
old=Image.open(tilepath).convert("P")
assert old.width==128 and old.height%8==0
start=old.height//8*16
assert start<512
image=Image.new("P",(128,256),0)
image.putpalette(old.getpalette())
image.paste(old,(0,0))
next_tile=start
with tempfile.TemporaryDirectory() as tmp:
    for building,(doorx,doory,variant) in enumerate(((5,8,"home"),(7,16,"relief"),(23,9,"supply"),(14,23,"abandoned"))):
        p=Path(tmp)/(variant+".png")
        subprocess.run([sys.executable,str(base/"create_cinderfall_house_art.py"),str(p),variant],check=True)
        art=Image.open(p)
        for my in range(4):
            for mx in range(4):
                x,y=doorx-2+mx,doory-3+my
                assert 0<=x<28 and 0<=y<29
                pos=y*28+x
                word=cells[pos]
                oldid=word&1023
                if (x,y)==(doorx,doory) or not (word&0x0c00): continue
                if oldid<512: continue
                idx=oldid-512
                assert idx<count
                entries=list(struct.unpack_from("<8H",meta,idx*16))
                for q in range(4):
                    n=next_tile
                    next_tile+=1
                    assert n<512, "Secondary tile budget exceeded"
                    sx,sy=mx*16+(q%2)*8,my*16+(q//2)*8
                    image.paste(art.crop((sx,sy,sx+8,sy+8)),(n%16*8,n//16*8))
                    entries[4+q]=(512+n)|(12<<12)
                newid=len(meta)//16
                meta.extend(struct.pack("<8H",*entries))
                attrs.extend(attrs[idx*stride:(idx+1)*stride])
                cells[pos]=(word&~1023)|(512+newid)
assert len(meta)>count*16,"No eligible house cells found"
before=struct.unpack("<812H",mapfile.read_bytes())
assert all((a&~1023)==(b&~1023) for a,b in zip(before,cells))
for x,y in ((5,8),(14,8),(7,16),(23,9),(23,17),(14,23),(5,25)):
    assert cells[y*28+x]==before[y*28+x]
image=image.crop((0,0,128,((next_tile+15)//16)*8))
image.save(tilepath)
meta_path.write_bytes(meta)
attrs_path.write_bytes(attrs)
mapfile.write_bytes(struct.pack("<812H",*cells))
print("Installed timber home overlay; doorway and collision bits preserved")
