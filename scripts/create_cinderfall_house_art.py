#!/usr/bin/env python3
from PIL import Image, ImageDraw
from pathlib import Path
import sys
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path("house-preview.png")
palette=[(0,0,0),(24,24,34),(52,49,59),(91,86,89),(143,125,111),(201,172,139),(75,39,43),(143,61,53),(216,94,54),(249,159,67),(255,222,133),(32,29,37),(93,112,122),(164,175,171),(161,155,81),(244,224,187)]
im=Image.new("P",(64,64),0)
im.putpalette([v for rgb in palette for v in rgb]+[0]*720)
d=ImageDraw.Draw(im)
d.rectangle((5,28,58,60),fill=2,outline=1)
d.rectangle((8,31,55,54),fill=5)
for y in range(54,60,3):
    d.line((6,y,57,y),fill=3)
    for x in range(8+(y%2)*4,58,8): d.line((x,y,x,y+2),fill=1)
for x in (8,25,39,54): d.rectangle((x,30,x+2,54),fill=6)
d.rectangle((8,32,55,34),fill=6)
d.rectangle((8,51,55,53),fill=6)
for x in (13,43):
    d.rectangle((x,37,x+9,47),fill=1)
    d.rectangle((x+2,39,x+7,45),fill=9)
    d.line((x+4,39,x+4,45),fill=6)
    d.line((x+2,42,x+7,42),fill=6)
    d.line((x-1,48,x+10,48),fill=3,width=2)
d.rectangle((27,40,37,60),fill=1)
d.rectangle((29,42,35,59),fill=6)
d.line((31,43,31,58),fill=7)
d.point((34,51),fill=10)
d.polygon([(1,31),(13,9),(50,9),(62,31),(62,35),(1,35)],fill=2,outline=1)
for y in range(12,32,4):
    left=max(3,13-(y-9)//2)
    right=min(60,50+(y-9)//2)
    d.line((left,y,right,y),fill=12)
    d.line((left,y+2,right,y+2),fill=1)
    for x in range(left+4+(y//4%2)*3,right,8): d.line((x,y,x,y+2),fill=3)
d.line((13,9,50,9),fill=13,width=2)
d.line((2,34,61,34),fill=1,width=2)
d.rectangle((43,3,51,18),fill=4,outline=1)
d.line((44,10,50,10),fill=3)
d.rectangle((41,2,53,5),fill=3,outline=1)
# Distinct architectural variants share the same native palette.
variant=sys.argv[2] if len(sys.argv)>2 else "home"
if variant=="relief":
    for y in range(9,32):
        for x in range(2,62):
            c=im.getpixel((x,y))
            if c in (2,12,13): im.putpixel((x,y),{2:7,12:8,13:9}[c])
    d.rectangle((25,17,38,29),fill=1)
    d.rectangle((26,18,37,28),fill=15)
    d.rectangle((30,19,33,27),fill=8)
    d.rectangle((27,22,36,25),fill=8)
elif variant=="supply":
    d.rectangle((10,36,53,42),fill=2,outline=1)
    for x in range(11,53,6):
        d.rectangle((x,37,x+2,41),fill=13)
    for x,y in ((3,51),(49,51)):
        d.rectangle((x,y,x+10,y+9),fill=4,outline=1)
        d.line((x+1,y+1,x+9,y+8),fill=6)
        d.line((x+9,y+1,x+1,y+8),fill=6)
elif variant=="abandoned":
    for x in (13,43):
        d.rectangle((x+2,39,x+7,45),fill=1)
        d.line((x,38,x+9,46),fill=4,width=2)
        d.line((x,46,x+9,38),fill=3,width=2)
    d.polygon([(18,12),(26,12),(24,18),(30,22),(21,26),(16,20)],fill=1)
    d.line((47,48,43,53,46,57),fill=1)
elif variant!="home":
    raise ValueError(variant)
im.save(out,transparency=0)
print("Created 64x64 indexed house prototype:",out)
