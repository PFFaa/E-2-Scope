"""Build offline solder tables and the six landscape printing sheets."""
from csv import reader
from html import escape
from pathlib import Path

here=Path(__file__).resolve().parent
style="""*{box-sizing:border-box}body{max-width:1080px;margin:1.4rem auto;padding:0 1rem;color:#183943;font:16px/1.5 'Microsoft YaHei',sans-serif}a{color:#005768}table{width:100%;border-collapse:collapse;margin:1rem 0 2rem}td,th{text-align:left;padding:.3rem .5rem;border-bottom:1px solid #c3d6d2}th{background:#e9f1ef}tr:nth-child(even){background:#f6f8f7}input{font:inherit;padding:.35rem .5rem;margin:.5rem}h1,h2{color:#064754}label{display:block}header{position:sticky;top:0;background:white;border-bottom:1px solid #b5ccca}header a{padding-right:1rem}@media print{header{position:static}label,a{display:none}tr{break-inside:avoid}td,th{font-size:9pt}}"""
parts=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>查器件与焊线</title><style>'+style+'</style><body><header><a href="../ASSEMBLY.html">返回装配步骤</a><a href="#jump">板内桥线</a><label>按器件、网络或坐标筛选 <input id="q" type="search" placeholder="例如 U1、C1_SUM 或 (+0,+0)"></label></header><h1>逐引脚与逐桥线</h1><p>正面坐标以 G0 为 (0,0)，每格 1.27 mm。外部端子写实际针号；同一网络的所有端点相通。板内跳线按下表接，面板与主板按装配步骤接。NC 每个端子单独绝缘。</p>']
for file,title,id_ in [('pins.csv','器件脚 / 外部接头','pin'),('jumpers.csv','板内桥线 W','jump')]:
    rows=list(reader((here/file).read_text(encoding='utf-8-sig').splitlines()))
    parts.append(f'<h2 id="{id_}">{title}</h2><table><thead><tr>'+''.join(f'<th>{escape(col)}</th>' for col in rows[0])+'</tr></thead><tbody>')
    for row in rows[1:]:
        parts.append('<tr>'+''.join(f'<td>{escape(v)}</td>' for v in row)+'</tr>')
    parts.append('</tbody></table>')
parts.append("""<script>const field=document.getElementById('q');field.addEventListener('input',()=>{const term=field.value.trim().toLowerCase();document.querySelectorAll('tbody tr').forEach(row=>row.hidden=!row.textContent.toLowerCase().includes(term));});</script></body></html>""")
(here/'tables.html').write_text(''.join(parts),encoding='utf8')

sheets=['common','channel-1','channel-2','pads-top','pads-bottom','wires-top']
html="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>前端与整机图纸</title><style>@page{size:A4 landscape;margin:7mm}body{margin:0}section{height:195mm;display:grid;align-items:center;break-after:page}section:last-child{break-after:auto}img{width:100%;max-height:192mm}</style>"""
(here/'print.html').write_text(html+''.join(f'<section><img src="{n}.svg" alt="{n}"></section>' for n in sheets)+'</html>',encoding='utf8')

