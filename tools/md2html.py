import markdown, sys
css = """
@font-face{font-family:Cairo;font-weight:700;src:url(../assets/fonts/cairo-arabic-700-normal.woff2) format('woff2');unicode-range:U+0600-06FF,U+FB50-FDFF,U+FE70-FEFC}
@font-face{font-family:Cairo;font-weight:700;src:url(../assets/fonts/cairo-latin-700-normal.woff2) format('woff2');unicode-range:U+0000-00FF}
@font-face{font-family:Cairo;font-weight:600;src:url(../assets/fonts/cairo-arabic-600-normal.woff2) format('woff2');unicode-range:U+0600-06FF,U+FB50-FDFF,U+FE70-FEFC}
@font-face{font-family:Baloo;font-weight:800;src:url(../assets/fonts/baloo-bhaijaan-2-arabic-800-normal.woff2) format('woff2');unicode-range:U+0600-06FF,U+FB50-FDFF,U+FE70-FEFC}
body{font-family:Cairo,Tahoma,sans-serif;font-weight:600;color:#51416F;background:#EFECFC;margin:0;line-height:1.8}
main{max-width:1150px;margin:0 auto;background:#FAF8F3;padding:28px 34px;border-radius:24px;margin-top:20px;margin-bottom:20px}
h1,h2{font-family:Baloo,Cairo,sans-serif;font-weight:800}
h1{font-size:30px;border-bottom:4px solid #9875DC;padding-bottom:6px}
h2{font-size:22px;margin-top:30px;color:#51416F;background:#E3DBF8;padding:4px 14px;border-radius:12px;display:inline-block}
table{width:100%;border-collapse:collapse;margin:10px 0;font-size:14px;background:#fff}
th{background:#9875DC;color:#fff;font-weight:700}
th,td{border:1px solid #E3DBF8;padding:6px 8px;vertical-align:top;text-align:right}
tr:nth-child(even) td{background:#F7F4FE}
code{direction:ltr;unicode-bidi:embed;background:#EFECFC;padding:0 4px;border-radius:4px;font-size:12px}
@media print{body{background:#fff}main{margin:0;padding:0}h2{break-after:avoid}tr{break-inside:avoid}}
"""
src, out, title = sys.argv[1:4]
body = markdown.markdown(open(src, encoding='utf-8').read(), extensions=['tables'])
open(out, 'w', encoding='utf-8').write(f'<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><title>{title}</title><style>{css}</style></head><body><main>{body}</main></body></html>')
