#!/usr/bin/env python3
import json,re,sys
from pathlib import Path
root=Path(sys.argv[1])
# Grant the existing engine flag in the new-game initialization routine.
p=root/"src/new_game.c"
s=p.read_text()
m=re.search(r"\bvoid\s+NewGameInitData\s*\(\s*void\s*\)\s*\{",s)
assert m,"NewGameInitData not found"
# Insert after the last initialization statement, so flag clearing cannot undo it.
start=m.end()
depth=1
i=start
while depth and i<len(s):
    if s[i]=="{": depth+=1
    elif s[i]=="}": depth-=1
    i+=1
assert depth==0
s=s[:i-1]+"    FlagSet(FLAG_SYS_B_DASH);\n"+s[i-1:]
if '#include "event_data.h"' not in s: s='#include "event_data.h"\n'+s
if '#include "constants/flags.h"' not in s: s='#include "constants/flags.h"\n'+s
p.write_text(s)
count=0
for p in (root/"data/maps").glob("*/map.json"):
    d=json.loads(p.read_text())
    if "allow_running" in d and not d["allow_running"]:
        d["allow_running"]=True
        p.write_text(json.dumps(d,indent=2)+"\n")
        count+=1
print("Starting running shoes enabled; updated map running permissions:",count)
