import os
"""Builds mywebar_magic_lab_TEMPLATE.json: one independent element per model / image / machine / box,
with transforms (metres, degrees), initial visibility and MyWebAR-style actions.
URLs use the placeholder {{BASE_URL}} which prepare_project.html replaces with
https://<user>.github.io/<repo>."""
import json, math, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = '{{BASE_URL}}'
els = []


def rot(local, yaw_deg):
    x, y, z = local
    t = math.radians(yaw_deg)
    return [x * math.cos(t) + z * math.sin(t), y, -x * math.sin(t) + z * math.cos(t)]


def place(center, yaw, local):
    o = rot(local, yaw)
    return [round(center[0] + o[0], 3), round(center[1] + o[1], 3), round(center[2] + o[2], 3)]


def model(id_, name, file, pos, yaw=0, scale=1.0, visible=True, actions=None, group=None, note=None):
    e = {"id": id_, "name": name, "type": "model3d", "format": "glb", "url": f"{B}/assets/models/{file}",
         "file": f"assets/models/{file}", "position": pos, "rotation": [0, yaw, 0], "scale": [scale] * 3,
         "visible": visible, "group": group, "actions": actions or []}
    if note:
        e["note"] = note
    els.append(e)


def image(id_, name, file, pos, width, yaw=0, visible=True, actions=None, group=None, billboard=False, note=None):
    w, h = Image.open(f'{ROOT}/assets/img/{file}').size
    e = {"id": id_, "name": name, "type": "image", "format": "png", "url": f"{B}/assets/img/{file}",
         "file": f"assets/img/{file}", "position": pos, "rotation": [0, yaw, 0],
         "size": [round(width, 3), round(width * h / w, 3)], "scale": [1, 1, 1], "billboard": billboard,
         "visible": visible, "group": group, "actions": actions or []}
    if note:
        e["note"] = note
    els.append(e)


def anim_start(i=0, loop=True):
    return {"trigger": "start", "type": "playAnimation", "animationIndex": i, "loop": loop}


def anim_click(target, i, loop=True, source="self"):
    return {"trigger": "click", "source": source, "type": "playAnimation", "target": target, "animationIndex": i, "loop": loop}


def show(target, source="self"):
    return {"trigger": "click", "source": source, "type": "show", "target": target}


def hide(target, source="self"):
    return {"trigger": "click", "source": source, "type": "hide", "target": target}


def open_url(url):
    return {"trigger": "click", "source": "self", "type": "openUrl", "url": url, "newTab": True}


# ---------------- environment
model('lab_floor', 'أرضية المختبر', 'lab_floor.glb', [0, 0, 0], group='environment')
model('lab_wall', 'جدار المختبر', 'lab_wall.glb', [0, 0, 0], group='environment')
image('title_main', 'عنوان: مختبر المجسمات السحري', 'title_main.png', [0, 1.42, -1.12], 1.15, group='titles')
image('title_sub', 'عنوان فرعي: اكتشف، فكّر، استنتج', 'title_sub.png', [0, 1.24, -1.11], 0.56, group='titles')

# ---------------- robot (side)
RB = [1.0, 0, 0.42]
model('robot_lammah', 'الروبوت لمّاح', 'robot_lammah.glb', RB, yaw=-40, scale=1.0, group='robot',
      actions=[anim_start(0), hide('bubble_welcome'), show('bubble_story')])
image('bubble_welcome', 'فقاعة ترحيب صغيرة', 'bubble_welcome.png', [0.86, 0.66, 0.46], 0.34, yaw=-25, group='robot',
      actions=[hide('bubble_welcome'), show('bubble_story')])
image('bubble_story', 'فقاعة قصة المهمة (مخفية)', 'bubble_story.png', [0.8, 0.74, 0.46], 0.44, yaw=-25, visible=False, group='robot',
      actions=[hide('bubble_story'), show('bubble_welcome')])


# ---------------- detectors
def detector(key, title_ar, center, yaw, machine_file, solids, plate_file, q_file, c_file, anim_index, pillar_z):
    g = f'machine_{key}'
    model(f'machine_{key}', f'{title_ar} – الآلة', machine_file, center, yaw, group=g)
    targets = [s[0] for s in solids]
    for sid, sname, sfile, local in solids:
        model(sid, sname, sfile, place(center, yaw, local), yaw, group=g,
              actions=[anim_start(0), anim_click(sid, anim_index)])
    btn_local = [0, 0.035, solids_btn_z[key]]
    btn_actions = [anim_click('btn_' + key, 0, loop=False)] + [anim_click(t, anim_index) for t in targets] + \
                  [show(f'question_{key}'), show(f'verify_{key}')]
    model(f'btn_{key}', f'{title_ar} – زر الكشف', 'button_detect.glb', place(center, yaw, btn_local), yaw, group=g,
          actions=btn_actions, note='Remove the automatic "Play animation on start" from this button.')
    image(f'label_btn_{key}', f'{title_ar} – كلمة «اكشف»', 'label_detect.png',
          place(center, yaw, [0, 0.13, btn_local[2] + 0.03]), 0.12, yaw, group=g, actions=btn_actions)
    image(f'plate_{key}', f'{title_ar} – اللوحة', plate_file, place(center, yaw, [0, 0.66, pillar_z]), 0.42, yaw, group=g)
    image(f'verify_{key}', f'{title_ar} – زر «تحقّق» (مخفي)', 'btn_verify.png', place(center, yaw, [0, 0.545, pillar_z + 0.04]), 0.24, yaw,
          visible=False, group=g, actions=[hide(f'question_{key}'), show(f'conclusion_{key}'), hide(f'verify_{key}')])
    image(f'question_{key}', f'{title_ar} – بطاقة الأسئلة (مخفية)', q_file, place(center, yaw, [0, 0.9, pillar_z]), 0.44, yaw,
          visible=False, group=g)
    image(f'conclusion_{key}', f'{title_ar} – الاستنتاج المصوّر (مخفي)', c_file, place(center, yaw, [0, 0.95, pillar_z - 0.01]), 0.44, yaw,
          visible=False, group=g)


solids_btn_z = {'faces': 0.355, 'vertices': 0.275, 'edges': 0.235}
detector('faces', 'كاشف الأوجه', [-0.82, 0, -0.1], 42, 'machine_faces.glb',
         [('cube_small', 'مكعب صغير', 'cube_small.glb', [0.14, 0.062, 0.03]),
          ('cube_large', 'مكعب كبير', 'cube_large.glb', [-0.09, 0.062, -0.02])],
         'plate_faces.png', 'question_faces.png', 'conclusion_faces.png', 1, -0.3)
detector('vertices', 'كاشف الرؤوس', [-0.45, 0, -0.84], 14, 'machine_vertices.glb',
         [('pyramid_square', 'هرم ذو قاعدة مربعة', 'pyramid_square.glb', [0, 0.062, 0.0])],
         'plate_vertices.png', 'question_vertices.png', 'conclusion_vertices.png', 1, -0.22)
detector('edges', 'كاشف الأحرف', [0.5, 0, -0.8], -16, 'machine_edges.glb',
         [('cube_edges', 'مكعب (أحرف)', 'cube_edges.glb', [0.2, 0.062, 0.0]),
          ('cuboid_edges', 'متوازي مستطيلات (أحرف)', 'cuboid_edges.glb', [-0.15, 0.062, 0.0])],
         'plate_edges.png', 'question_edges.png', 'conclusion_edges.png', 1, -0.17)

# ---------------- transformation machine (centre)
TC = [0, 0, 0.05]
model('machine_transform', 'آلة التحول السحري – المنصة', 'machine_transform.glb', TC, group='machine_transform')
model('transform_model', 'مكعب يتحول إلى متوازي مستطيلات', 'transform_cube_to_cuboid.glb', [0, 0.083, 0.05], group='machine_transform',
      note='Animations: 0 = full cycle (cube → cuboid → hold → back, 12 s), 1 = stretch once, 2 = back to cube. '
           'Remove the automatic "Play animation on start" so it starts as a cube.')
tbtn = [anim_click('btn_transform', 0, loop=False), anim_click('transform_model', 0, loop=True),
        show('question_transform'), show('verify_transform')]
model('btn_transform', 'آلة التحول – زر «حوِّل»', 'button_transform.glb', [0, 0.04, 0.46], group='machine_transform', actions=tbtn)
image('label_btn_transform', 'آلة التحول – كلمة «حوِّل»', 'label_transform.png', [0, 0.14, 0.5], 0.13, group='machine_transform', actions=tbtn)
image('plate_transform', 'آلة التحول – اللوحة', 'plate_transform.png', [0, 0.47, -0.4], 0.4, group='machine_transform')
image('verify_transform', 'آلة التحول – زر «تحقّق» (مخفي)', 'btn_verify.png', [0, 0.6, -0.42], 0.22, visible=False,
      group='machine_transform', actions=[hide('question_transform'), show('conclusion_transform'), hide('verify_transform')])
image('question_transform', 'آلة التحول – بطاقة الأسئلة (مخفية)', 'question_transform.png', [0, 0.8, -0.45], 0.4,
      visible=False, group='machine_transform')
image('conclusion_transform', 'آلة التحول – الاستنتاج المصوّر (مخفي)', 'conclusion_transform.png', [0, 0.86, -0.46], 0.42,
      visible=False, group='machine_transform')

# ---------------- activity boxes (front)
TRAIN = f'{B}/training/index.html'
ASSESS = f'{B}/assessment/index.html'
model('box_training', 'صندوق النشاط التدريبي', 'box_training.glb', [-0.42, 0, 0.8], yaw=12, group='boxes',
      actions=[anim_start(0), open_url(TRAIN)])
image('label_training', 'لوحة: النشاط التدريبي', 'label_training.png', [-0.42, 0.42, 0.82], 0.34, yaw=12, group='boxes', actions=[open_url(TRAIN)])
model('box_assessment', 'صندوق النشاط التقويمي', 'box_assessment.glb', [0.42, 0, 0.8], yaw=-12, group='boxes',
      actions=[anim_start(0), open_url(ASSESS)])
image('label_assessment', 'لوحة: النشاط التقويمي', 'label_assessment.png', [0.42, 0.45, 0.82], 0.34, yaw=-12, group='boxes', actions=[open_url(ASSESS)])

tpl = {
    "_comment": "Magic Solids Lab scene manifest. Units: metres; rotation: degrees (Y = yaw). "
                "Placeholder {{BASE_URL}} is replaced by prepare_project.html. This is a neutral, documented scene "
                "description; see README.md for how it maps onto the MyWebAR editor / your exported project format.",
    "schema": "magic-solids-lab/scene@1",
    "project": {"name": "مختبر المجسمات السحري", "story": "مدينة المجسمات المفقودة", "subject": "الرياضيات",
                "grade": "الثاني الابتدائي", "lesson": "وصف المجسمات", "type": "AR in the Real World (World Tracking)",
                "language": "ar", "baseUrl": B},
    "links": {"training": TRAIN, "assessment": ASSESS},
    "palette": {"background": "#EFECFC", "lavender": "#9875DC", "turquoise": "#A8DDD5", "sky": "#C5DDF5",
                "cream": "#FAF8F3", "ink": "#51416F", "gold_rewards_only": "#EBC66B"},
    "elements": els,
}
with open(f'{ROOT}/mywebar_magic_lab_TEMPLATE.json', 'w', encoding='utf-8') as f:
    json.dump(tpl, f, ensure_ascii=False, indent=2)
print(len(els), 'elements')
