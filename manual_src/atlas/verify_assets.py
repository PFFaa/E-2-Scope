"""Verify each independent GLB, its file:// payload and printed atlas membership."""
from pathlib import Path
import base64
import json
import math
import struct
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
catalogue = json.loads((ROOT / "catalogue.json").read_text("utf8"))
pages = json.loads((ROOT / "pages.json").read_text("utf8"))
unique = {p["id"] for p in catalogue}
assert len(unique) == len(catalogue)
assert {key for page in pages for key in page["parts"]} == unique
assert [i for i, p in enumerate(pages, 1) if p["gate"]] == [6, 12, 18, 24]
ns = {"s": "http://www.w3.org/2000/svg"}
for page in pages:
    svg = ET.parse(ROOT / page["art"]).getroot()
    assert (svg.get("width"), svg.get("height")) == ("650", "350")
    renders = svg.findall(".//s:image", ns)
    assert len(renders) >= len(page["parts"])
    for view in renders:
        data = base64.b64decode(view.get("href").split(",", 1)[1], validate=True)
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
    if {"screw","nut","standoff"} <= set(page["parts"]):
        sizes = [node.text for node in svg.findall(".//s:text", ns) if node.get("text-anchor")=="middle"]
        assert sizes == ["M2","M2.5","M3"] * 3, sizes
    assert 1 <= len(page["steps"]) <= 5 and page["ok"] and page["fix"]
triangles = 0
for part in catalogue:
    key = part["id"]
    blob = (ROOT / part["model"]).read_bytes()
    magic, version, total = struct.unpack_from("<4sII", blob)
    assert (magic, version, total) == (b"glTF", 2, len(blob)), key
    plen, typ = struct.unpack_from("<I4s", blob, 12)
    gltf = json.loads(blob[20:20 + plen])
    blen, btyp = struct.unpack_from("<I4s", blob, 20 + plen)
    data = blob[28 + plen:]
    assert (typ, btyp, len(data)) == (b"JSON", b"BIN\0", blen)
    assert gltf["extras"]["part"] == key
    assert len(gltf["extras"]["hotspots"]) == len(part["hotspots"]) > 0, key
    if key in ("screw","nut","standoff"):
        spots = gltf["extras"]["hotspots"]
        assert [spot["label"].split(" · ")[0] for spot in spots] == ["M2","M2.5","M3"]
        xs = [spot["position"][0] for spot in spots]
        assert xs[0] < xs[1] < xs[2]
    encoded = (ROOT / "offline" / (key + ".js")).read_text("utf8").strip()
    wrapped_key, wrapped = json.loads("[" + encoded.removeprefix("window.atlasModel(").removesuffix(");") + "]")
    assert wrapped_key == key and base64.b64decode(wrapped, validate=True) == blob
    def read(aid):
        a = gltf["accessors"][aid]
        view = gltf["bufferViews"][a["bufferView"]]
        start = view["byteOffset"]
        size = view["byteLength"]
        assert start + size <= len(data)
        fmt = {5123: "<H", 5125: "<I", 5126: "<fff"}[a["componentType"]]
        assert size == a["count"] * struct.calcsize(fmt)
        return list(struct.iter_unpack(fmt, data[start:start + size]))
    for prim in gltf["meshes"][0]["primitives"]:
        pos = read(prim["attributes"]["POSITION"])
        normals = read(prim["attributes"]["NORMAL"])
        indices = read(prim["indices"])
        assert len(pos) == len(normals)
        assert prim["mode"] == 4 and len(indices) > 0 and len(indices) % 3 == 0
        assert all(0 <= i < len(pos) for i, in indices)
        assert all(all(math.isfinite(x) for x in p) for p in pos)
        assert all(.995 < math.hypot(*n) < 1.005 for n in normals)
        triangles += len(indices) // 3
print(f"{len(unique)} independent GLBs and local copies matched; {triangles} indexed triangles.")
print(f"{len(pages)} printable plates. All item IDs pictured. Physical checkpoints at 6/12/18/24.")

