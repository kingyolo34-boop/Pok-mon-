#!/usr/bin/env python3
"""Extract the legacy map builder without importing or executing it."""
import ast, base64, zlib
from pathlib import Path
root=Path(__file__).resolve().parent
tree=ast.parse((root/"apply_cinderfall_map.py").read_text())
for node in tree.body:
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="EMBEDDED" for t in node.targets):
        source=zlib.decompress(base64.b64decode(ast.literal_eval(node.value),validate=True))
        ast.parse(source.decode("utf-8"))
        target=root/"cinderfall_readable.py"
        target.write_bytes(source)
        print(target)
        break
else:
    raise RuntimeError("Embedded map source not found")
