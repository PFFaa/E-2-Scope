"""Depth-tested mesh projection for print; original triangles remain in separate GLBs."""
import base64
from math import ceil, floor
from struct import pack
import zlib

def embedded_mesh(faces, rect, xy, depth_for_point):
    x, y, w, h = rect
    # Two samples across each print-diagram pixel retain thin IC leads on paper.
    scale = 2
    width, height = ceil(w * scale), ceil(h * scale)
    depth = [-float("inf")] * (width * height)
    pixels = bytearray(b"\xff\xff\xff" * (width * height))
    for face, color in faces:
        points = []
        for pt in face:
            u, v = xy(pt)
            points.append(((u - x) * scale, (v - y) * scale, depth_for_point(pt)))
        a = points[0]
        for corner in range(1, len(points) - 1):
            b, c = points[corner:corner + 2]
            bx, by = b[0]-a[0], b[1]-a[1]
            cx, cy = c[0]-a[0], c[1]-a[1]
            det = bx*cy - by*cx
            if abs(det) < 1e-8:
                continue
            x0 = max(0, floor(min(a[0], b[0], c[0])))
            x1 = min(width-1, ceil(max(a[0], b[0], c[0])))
            y0 = max(0, floor(min(a[1], b[1], c[1])))
            y1 = min(height-1, ceil(max(a[1], b[1], c[1])))
            du, dv = cy/det, -by/det
            dz1, dz2 = b[2]-a[2], c[2]-a[2]
            for row in range(y0, y1+1):
                dx, dy = x0+.5-a[0], row+.5-a[1]
                u, v = (dx*cy-dy*cx)/det, (bx*dy-by*dx)/det
                idx = row*width + x0
                for _ in range(x0, x1+1):
                    if u >= -1e-6 and v >= -1e-6 and u+v <= 1.000001:
                        z = a[2] + u*dz1 + v*dz2
                        if z >= depth[idx]:
                            depth[idx] = z
                            pixels[3*idx:3*idx+3] = color
                    u += du
                    v += dv
                    idx += 1
    def chunk(kind, payload):
        return (pack(">I", len(payload)) + kind + payload +
                pack(">I", zlib.crc32(kind+payload) & 0xffffffff))
    stride = width*3
    rows = b"".join(b"\0" + pixels[i:i+stride] for i in range(0,len(pixels),stride))
    header = pack(">2I5B",width,height,8,2,0,0,0)
    png = b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",header)+chunk(b"IDAT",zlib.compress(rows,8))+chunk(b"IEND",b"")
    data = base64.b64encode(png).decode("ascii")
    return f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="none" href="data:image/png;base64,{data}" />'

