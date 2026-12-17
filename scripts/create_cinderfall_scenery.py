#!/usr/bin/env python3
"""Generate original scenery prototypes; not installed into ROM until tile allocation is verified."""
from PIL import Image,ImageDraw
from pathlib import Path
import sys
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
palette=[(0,0,0),(37,30,37),(65,42,39),(104,65,45),(145,91,54),(92,37,39),(146,48,37),(190,75,36),(224,120,48),(246,168,74),(50,54,62),(81,87,94),(118,124,128),(163,164,153),(207,199,170),(246,224,169)]
def image(w,h):
    im=Image.new("P",(w,h),0);im.putpalette([v for c in palette for v in c]+[0]*(768-48));return im
im=image(32,48);d=ImageDraw.Draw(im)
d.ellipse((6,39,27,46),fill=1)
d.polygon([(12,42),(14,20),(19,20),(20,42),(24,44),(8,44)],fill=2)
d.line([(16,25),(16,40),(13,43)],fill=4,width=2)
for x,y,r in [(16,13,12),(9,20,8),(23,20,8),(15,25,10),(9,9,6),(23,9,6)]:
    d.ellipse((x-r,y-r,x+r,y+r),fill=5,outline=1)
    d.ellipse((x-r+2,y-r+1,x+r-2,y+r-3),fill=6)
    d.ellipse((x-r+3,y-r+2,x+r-4,y+r-5),fill=7)
    d.line([(x-r+4,y),(x-1,y-r+3),(x+3,y-r+4)],fill=8,width=2)
im.save(out/"autumn_tree.png",transparency=0)
im=image(32,48);d=ImageDraw.Draw(im)
d.polygon([(3,39),(10,35),(23,35),(29,39),(29,44),(3,44)],fill=10,outline=1)
d.polygon([(6,39),(12,36),(22,36),(26,39)],fill=13)
d.rectangle((10,27,22,36),fill=11,outline=1)
d.line((12,28,12,34),fill=13,width=2)
d.polygon([(16,4),(19,12),(27,9),(24,21),(19,25),(19,30),(13,30),(13,25),(8,21),(5,9),(13,12)],fill=12,outline=1)
d.line([(16,6),(16,24),(14,28)],fill=14,width=2)
d.line([(7,12),(11,19),(14,21)],fill=13,width=2)
d.line([(25,12),(21,19),(18,21)],fill=10,width=2)
im.save(out/"ash_monument.png",transparency=0)
print("Created two original 16-color scenery prototypes")
