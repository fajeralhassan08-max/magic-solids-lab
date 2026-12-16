import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import json
T = json.load(open(ROOT + '/mywebar_magic_lab_TEMPLATE.json', encoding='utf-8'))
E = {e['id']: e for e in T['elements']}


def act(a, src):
    t = a['type']
    if t == 'playAnimation' and a['trigger'] == 'start':
        return f"Play 3D Model Animation On Start → index {a['animationIndex']}{' (loop)' if a['loop'] else ''}"
    if t == 'playAnimation':
        tgt = a.get('target', src)
        return f"Play/Pause Animation On Click → على `{tgt}`، index {a['animationIndex']}{' (loop)' if a['loop'] else ''}"
    if t == 'show':
        return f"Show Object On Click → `{a['target']}`"
    if t == 'hide':
        return f"Hide Object On Click → `{a['target']}`"
    if t == 'openUrl':
        return f"Open Webpage On Click → `{a['url']}`"
    return t


fmt = lambda v: ', '.join(f'{x:g}' for x in v)
lines = ['| # | المعرّف (id) | الاسم في المحرر | الملف | الموقع x, y, z (م) | الدوران Y° | الحجم | الظهور في البداية | الإجراءات (مصدر الحدث = هذا العنصر) |',
         '|---|---|---|---|---|---|---|---|---|']
for i, e in enumerate(T['elements'], 1):
    size = f"عرض {e['size'][0]:g} م" if e['type'] == 'image' else f"مقياس {e['scale'][0]:g}"
    acts = '<br>'.join(act(a, e['id']) for a in e['actions']) or '—'
    lines.append(f"| {i} | `{e['id']}` | {e['name']} | `{e['file']}` | {fmt(e['position'])} | {e['rotation'][1]:g} | {size} | {'ظاهر' if e['visible'] else '**مخفي**'} | {acts} |")
open(ROOT + '/docs/elements_and_actions.md', 'w', encoding='utf-8').write(
    '# جدول عناصر المشهد وإجراءاتها في MyWebAR\n\n'
    'كل صف عنصر مستقل في المحرر. الوحدات بالمتر، والدوران حول المحور Y بالدرجات. '
    'الرابط الكامل لكل ملف = الرابط الأساسي (من أداة التجهيز) + مسار الملف.\n\n'
    'عند إضافة أي نموذج GLB تضيف MyWebAR تلقائيًا إجراء «Play 3D Animation On Start»؛ أبقه فقط حيث يذكره الجدول، واحذفه من الأزرار ومن `transform_model`.\n\n'
    + '\n'.join(lines) + '\n')
print(len(lines) - 2, 'rows')
