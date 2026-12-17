#!/usr/bin/env python3
"""Apply Cinderfall v2 pixel art to Emerald tiles, keeping all map/collision data.

The repo asset is zlib-compressed 4-bit palette-index art for the 46 original
16x16 Cinderfall metatiles. This *only* updates their 184 hardware 8x8 images.
"""
from pathlib import Path
from PIL import Image
import base64, hashlib, sys, zlib

project = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
asset = Path(__file__).resolve().parents[1] / "assets/cinderfall_polished_metatile_pixels_v2.txt"
pixels = zlib.decompress(base64.b64decode(asset.read_text().strip(), validate=True))
assert len(pixels) == 46 * 4 * 64, len(pixels)
assert hashlib.sha256(pixels).hexdigest() == "9a4faa17b9df12926a2b28c0716cbcf23ba99107da5384c5c225c57fe964a352", "Pixel art data mismatch"

root = project / "data/tilesets/secondary/petalburg"
# V3 first palette pass: warm terracotta and readable masonry.
palette = [(0,0,0), (24,24,34), (52,49,59), (91,86,89),
           (143,125,111), (201,172,139), (75,39,43), (143,61,53),
           (216,94,54), (249,159,67), (255,222,133), (32,29,37),
           (93,112,122), (164,175,171), (161,155,81), (244,224,187)]
(root / "palettes/12.pal").write_text(
    "JASC-PAL\n0100\n16\n" + "".join(f"{r} {g} {b}\n" for r,g,b in palette),
    encoding="utf-8")

source = root / "tiles.png"
image = Image.open(source).convert("P")
assert image.width == 128 and image.height >= 176
assert (root / "metatiles.bin").stat().st_size > 144 * 16
for n in range(46 * 4):
    index = 160 + n
    x = index % 16 * 8
    y = index // 16 * 8
    tile = Image.frombytes("P", (8, 8), pixels[n*64:(n+1)*64])
    image.paste(tile,(x,y))
# Add restrained highlights within solid areas of each hardware tile.
for n in range(184):
    index=160+n
    ox,oy=index%16*8,index//16*8
    for y in range(1,7):
        for x in range(1,7):
            p=(ox+x,oy+y)
            c=image.getpixel(p)
            if c not in (3,4,7,12): continue
            if (x*13+y*7+n*11)%37!=0: continue
            if all(image.getpixel((p[0]+dx,p[1]+dy))==c for dx,dy in ((-1,0),(1,0),(0,-1),(0,1))):
                image.putpixel(p,{3:4,4:5,7:8,12:13}[c])
# Architectural surface detailing: staggered courses on broad roof and wall
# surfaces, retaining existing outlines, openings and transparent pixels.
original=image.copy()
for m in range(46):
    def point(x,y):
        n=160+m*4+(y//8)*2+x//8
        return (n%16*8+x%8,n//16*8+y%8)
    for y in range(1,15):
        for x in range(1,15):
            p=point(x,y)
            c=original.getpixel(p)
            if c not in (4,7): continue
            if not all(original.getpixel(point(x+dx,y+dy))==c for dx,dy in ((-1,0),(1,0),(0,-1),(0,1))): continue
            if c==7:
                if y%4==0: image.putpixel(p,6)
                elif y%4==1: image.putpixel(p,8)
                elif (x+(y//4%2)*3)%6==0: image.putpixel(p,6)
            else:
                if y%5==0: image.putpixel(p,3)
                elif (x+(y//5%2)*4)%8==0: image.putpixel(p,3)
                elif y%5==1 and x%3==0: image.putpixel(p,5)
image.save(source)
print("Cinderfall v2 graphics: 46 enhanced 16x16 metatiles, no collision or warp changes")
