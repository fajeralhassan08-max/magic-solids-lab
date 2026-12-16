import math, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts') + '/'
S = 2  # supersample

INK, LAV, TUR, SKY, CREAM, GOLD, BG = '#51416F', '#9875DC', '#A8DDD5', '#C5DDF5', '#FAF8F3', '#EBC66B', '#EFECFC'
LAV_L, LAV_XL, TUR_D, SKY_D = '#C9B8F0', '#E3DBF8', '#3FB3A0', '#5B9BD5'
FACES = ['#9875DC', '#A8DDD5', '#C5DDF5', '#B9A3EA', '#6FC7B8', '#8FBBEA']


def font(kind, size):
    path = {'head': 'baloo-bhaijaan-2-800.ttf', 'head7': 'baloo-bhaijaan-2-700.ttf',
            'body': 'cairo-700.ttf', 'body6': 'cairo-600.ttf'}[kind]
    return ImageFont.truetype(F + path, size * S, layout_engine=ImageFont.Layout.RAQM)


def rgba(h, a=255):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def canvas(w, h):
    return Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))


def finish(im, name):
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    im.save(os.path.join(OUT, name))
    return im


def text_w(t, f):
    b = f.getbbox(t, direction='rtl', language='ar')
    return b[2] - b[0], b


def draw_text(d, t, f, cx, y, fill=INK, anchor='center'):
    w, b = text_w(t, f)
    if anchor == 'center':
        x = cx * S - w / 2 - b[0]
    elif anchor == 'right':
        x = cx * S - w - b[0]
    else:
        x = cx * S - b[0]
    d.text((x, y * S), t, font=f, fill=fill, direction='rtl', language='ar')


def card(im, x0, y0, x1, y1, r=36, fill=CREAM, border=LAV, bw=5, falpha=246, shadow=True):
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([(x0 + 4) * S, (y0 + 10) * S, (x1 + 4) * S, (y1 + 10) * S], r * S, fill=rgba(INK, 50))
        sh = sh.filter(ImageFilter.GaussianBlur(9 * S))
        im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=rgba(fill, falpha), outline=rgba(border) if bw else None, width=bw * S)
    return d


def sparkle(d, cx, cy, r, col):
    pts = []
    for k in range(8):
        a = math.pi / 4 * k - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.32
        pts.append(((cx + rr * math.cos(a)) * S, (cy + rr * math.sin(a)) * S))
    d.polygon(pts, fill=rgba(col))


# ---------------------------------------------------------------- tiny isometric drawings
def iso(p, ox, oy, k):
    x, y, z = p
    return ((ox + (x - z) * 0.866 * k) * S, (oy + ((x + z) * 0.5 - y) * k) * S)


def draw_box_iso(d, ox, oy, w, h, dd, k, cols=(LAV_L, '#D9CCF4', '#ECE6FA'), edge=INK, ew=3):
    P = lambda x, y, z: iso((x, y, z), ox, oy, k)
    top = [P(0, h, 0), P(w, h, 0), P(w, h, dd), P(0, h, dd)]
    right = [P(w, 0, 0), P(w, h, 0), P(w, h, dd), P(w, 0, dd)]
    front = [P(0, 0, dd), P(w, 0, dd), P(w, h, dd), P(0, h, dd)]
    d.polygon(front, fill=rgba(cols[1]))
    d.polygon(right, fill=rgba(cols[2]))
    d.polygon(top, fill=rgba(cols[0]))
    for poly in (top, right, front):
        d.line(poly + [poly[0]], fill=rgba(edge), width=ew * S, joint='curve')


def draw_box_edges_groups(d, ox, oy, w, h, dd, k, ew=7):
    P = lambda x, y, z: iso((x, y, z), ox, oy, k)
    draw_box_iso(d, ox, oy, w, h, dd, k, edge='#B7AACF', ew=2)
    # hidden edges dashed-ish (lighter)
    hid = [((0, 0, 0), (w, 0, 0), SKY_D), ((0, 0, 0), (0, 0, dd), SKY_D), ((0, 0, 0), (0, h, 0), TUR_D)]
    for a, b, c in hid:
        A, B = P(*a), P(*b)
        for t in range(0, 10, 2):
            u0, u1 = t / 10, (t + 1) / 10
            d.line([(A[0] + (B[0] - A[0]) * u0, A[1] + (B[1] - A[1]) * u0), (A[0] + (B[0] - A[0]) * u1, A[1] + (B[1] - A[1]) * u1)], fill=rgba(c, 170), width=(ew - 2) * S)
    vis = [((0, h, 0), (w, h, 0), LAV), ((w, h, 0), (w, h, dd), LAV), ((w, h, dd), (0, h, dd), LAV), ((0, h, dd), (0, h, 0), LAV),
           ((w, 0, 0), (w, 0, dd), SKY_D), ((w, 0, dd), (0, 0, dd), SKY_D),
           ((w, 0, 0), (w, h, 0), TUR_D), ((w, 0, dd), (w, h, dd), TUR_D), ((0, 0, dd), (0, h, dd), TUR_D)]
    for a, b, c in vis:
        d.line([P(*a), P(*b)], fill=rgba(c), width=ew * S)


def draw_pyramid_iso(d, ox, oy, s, h, k, dots=True):
    P = lambda x, y, z: iso((x, y, z), ox, oy, k)
    A, B, C, D, T = P(0, 0, 0), P(s, 0, 0), P(s, 0, s), P(0, 0, s), P(s / 2, h, s / 2)
    d.polygon([D, C, T], fill=rgba('#D9CCF4'))
    d.polygon([B, C, T], fill=rgba('#ECE6FA'))
    for a, b in [(D, C), (C, B), (D, T), (C, T), (B, T)]:
        d.line([a, b], fill=rgba(INK), width=3 * S)
    for a, b in [(A, B), (A, D), (A, T)]:
        for t in range(0, 10, 2):
            u0, u1 = t / 10, (t + 1) / 10
            d.line([(a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0), (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)], fill=rgba(INK, 120), width=2 * S)
    if dots:
        for p in (A, B, C, D):
            d.ellipse([p[0] - 15 * S, p[1] - 15 * S, p[0] + 15 * S, p[1] + 15 * S], fill=rgba(TUR, 150))
            d.ellipse([p[0] - 9 * S, p[1] - 9 * S, p[0] + 9 * S, p[1] + 9 * S], fill=rgba(TUR_D))
        d.ellipse([T[0] - 15 * S, T[1] - 15 * S, T[0] + 15 * S, T[1] + 15 * S], fill=rgba(LAV_L, 170))
        d.ellipse([T[0] - 9 * S, T[1] - 9 * S, T[0] + 9 * S, T[1] + 9 * S], fill=rgba(LAV))


def badge(d, cx, cy, r, txt, fill=LAV, fg=CREAM, size=34):
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=rgba(fill))
    draw_text(d, txt, font('head', size), cx, cy - size * 0.78, fill=fg)


# ---------------------------------------------------------------- titles
def title_main():
    im = canvas(1400, 260)
    d = card(im, 30, 30, 1370, 220, r=95, border=LAV, bw=6)
    draw_text(d, 'مختبر المجسمات السحري', font('head', 90), 700, 44, fill=INK)
    for (x, y, r, c) in [(110, 125, 30, LAV), (160, 80, 14, TUR), (1290, 125, 30, TUR), (1240, 175, 14, LAV)]:
        sparkle(d, x, y, r, c)
    finish(im, 'title_main.png')


def title_sub():
    im = canvas(900, 150)
    d = card(im, 20, 18, 880, 128, r=55, fill=LAV, border=None, bw=0, falpha=255)
    draw_text(d, 'اكتشف، فكّر، استنتج', font('head', 64), 450, 18, fill=CREAM)
    finish(im, 'title_sub.png')


def bubble(name, lines, w=760, size=48):
    h = 60 + len(lines) * (size * 1.55) + 50
    im = canvas(w, int(h))
    d = card(im, 20, 20, w - 20, h - 70, r=46, border=TUR, bw=6)
    # tail (points down-left toward the robot)
    tail = [(90 * S, (h - 74) * S), (160 * S, (h - 74) * S), (70 * S, (h - 22) * S)]
    d.polygon(tail, fill=rgba(CREAM, 246))
    d.line([tail[1], tail[2], tail[0]], fill=rgba(TUR), width=6 * S)
    for i, ln in enumerate(lines):
        draw_text(d, ln, font('head7' if i == 0 else 'body', size if i == 0 else int(size * 0.82)), w / 2, 36 + i * size * 1.5)
    finish(im, name)


# ---------------------------------------------------------------- machine plates
def plate(name, title, sub, accent):
    im = canvas(820, 230)
    d = card(im, 20, 20, 800, 200, r=48, border=accent, bw=6)
    draw_text(d, title, font('head', 74), 410, 22)
    d.rounded_rectangle([170 * S, 128 * S, 650 * S, 182 * S], 27 * S, fill=rgba(accent, 90))
    draw_text(d, sub, font('body', 34), 410, 126)
    finish(im, name)


# ---------------------------------------------------------------- question cards (shown only after exploring)
def question(name, lines, accent=LAV):
    h = 90 + len(lines) * 84 + 30
    im = canvas(860, h)
    d = card(im, 20, 20, 840, h - 20, r=44, border=accent, bw=6)
    badge(d, 790, 72, 36, '؟', fill=accent, size=50)
    for i, ln in enumerate(lines):
        last = i == len(lines) - 1
        if last:
            d.rounded_rectangle([90 * S, (46 + i * 84) * S, 720 * S, (114 + i * 84) * S], 34 * S, fill=rgba(GOLD if False else LAV_XL))
        draw_text(d, ln, font('head7' if last else 'body', 48 if last else 44), 405, 44 + i * 84, fill=INK)
    finish(im, name)


def verify_button(name='btn_verify.png', txt='تحقّق من استنتاجك'):
    im = canvas(700, 160)
    d = card(im, 20, 16, 680, 136, r=60, fill=TUR_D, border=CREAM, bw=6, falpha=255)
    draw_text(d, txt, font('head', 52), 400, 26, fill=CREAM)
    # check mark
    d.line([(70 * S, 78 * S), (92 * S, 100 * S), (130 * S, 54 * S)], fill=rgba(CREAM), width=11 * S, joint='curve')
    finish(im, name)


def small_label(name, txt, col):
    im = canvas(300, 120)
    d = card(im, 14, 14, 286, 104, r=45, fill=col, border=CREAM, bw=5, falpha=255)
    draw_text(d, txt, font('head', 54), 150, 12, fill=CREAM)
    finish(im, name)


def box_label(name, title, sub, col):
    im = canvas(760, 250)
    d = card(im, 20, 20, 740, 225, r=52, border=col, bw=7)
    draw_text(d, title, font('head', 74), 380, 22)
    draw_text(d, sub, font('body', 38), 380, 136, fill=col if col != TUR else TUR_D)
    finish(im, name)


# ---------------------------------------------------------------- conclusion cards (visual explanation)
def concl_header(d, w, txt, accent):
    d.rounded_rectangle([40 * S, 40 * S, (w - 40) * S, 120 * S], 38 * S, fill=rgba(accent))
    draw_text(d, txt, font('head', 50), w / 2, 46, fill=CREAM)


def conclusion_faces():
    w, h = 900, 640
    im = canvas(w, h)
    d = card(im, 20, 20, w - 20, h - 20, r=46, border=TUR_D, bw=6)
    concl_header(d, w, 'استنتاجك الصحيح', TUR_D)
    draw_box_iso(d, 640, 290, 1, 1, 1, 66, cols=(FACES[0], FACES[2], FACES[1]))
    draw_box_iso(d, 250, 252, 1, 1, 1, 112, cols=(FACES[0], FACES[2], FACES[1]))
    badge(d, 640, 410, 38, '٦')
    badge(d, 250, 410, 38, '٦')
    draw_text(d, 'يتغيّر حجم المكعب،', font('head7', 46), w / 2, 462)
    draw_text(d, 'ولكن عدد أوجهه يبقى نفسه.', font('head7', 46), w / 2, 530)
    finish(im, 'conclusion_faces.png')


def conclusion_vertices():
    w, h = 900, 560
    im = canvas(w, h)
    d = card(im, 20, 20, w - 20, h - 20, r=46, border=TUR_D, bw=6)
    concl_header(d, w, 'استنتاجك الصحيح', TUR_D)
    draw_pyramid_iso(d, 540, 250, 1, 1.2, 135)
    # equation (RTL reading): ٤ في الأسفل + ١ في الأعلى = ٥
    y = 160
    d.rounded_rectangle([60 * S, y * S, 360 * S, (y + 70) * S], 34 * S, fill=rgba(TUR, 200))
    draw_text(d, '٤ في الأسفل', font('head7', 40), 210, y + 6)
    d.rounded_rectangle([60 * S, (y + 90) * S, 360 * S, (y + 160) * S], 34 * S, fill=rgba(LAV_L, 220))
    draw_text(d, '١ في الأعلى', font('head7', 40), 210, y + 96)
    draw_text(d, 'للهرم ٥ رؤوس', font('head', 60), w / 2, 432)
    finish(im, 'conclusion_vertices.png')


def conclusion_edges():
    w, h = 900, 600
    im = canvas(w, h)
    d = card(im, 20, 20, w - 20, h - 20, r=46, border=TUR_D, bw=6)
    concl_header(d, w, 'استنتاجك الصحيح', TUR_D)
    draw_box_edges_groups(d, 650, 205, 1, 1, 1, 95)
    draw_box_edges_groups(d, 245, 225, 1.9, 0.8, 1.0, 85)
    # legend chips: top / bottom / side
    chips = [(LAV, '٤ أعلى'), (SKY_D, '٤ أسفل'), (TUR_D, '٤ جانبية')]
    for i, (c, t) in enumerate(chips):
        x = 680 - i * 230
        d.rounded_rectangle([(x - 100) * S, 400 * S, (x + 100) * S, 456 * S], 28 * S, fill=rgba(c))
        draw_text(d, t, font('head7', 36), x, 402, fill=CREAM)
    draw_text(d, 'للمجسمين العدد نفسه: ١٢ حرفًا', font('head', 50), w / 2, 486)
    finish(im, 'conclusion_edges.png')


def conclusion_transform():
    w, h = 920, 640
    im = canvas(w, h)
    d = card(im, 20, 20, w - 20, h - 20, r=46, border=TUR_D, bw=6)
    concl_header(d, w, 'تغيّر الشكل... وبقيت الأعداد!', TUR_D)
    draw_box_iso(d, 690, 190, 1, 1, 1, 70, cols=(FACES[2], FACES[4], FACES[1]))
    # arrow (pointing left = forward in RTL reading)
    d.line([(560 * S, 245 * S), (440 * S, 245 * S)], fill=rgba(LAV), width=10 * S)
    d.polygon([(420 * S, 245 * S), (452 * S, 224 * S), (452 * S, 266 * S)], fill=rgba(LAV))
    draw_box_iso(d, 170, 200, 2, 1, 1, 70, cols=(FACES[2], FACES[4], FACES[1]))
    rows = [('الأوجه', '٦'), ('الرؤوس', '٨'), ('الأحرف', '١٢')]
    for i, (lab, n) in enumerate(rows):
        y = 350 + i * 62
        d.rounded_rectangle([110 * S, y * S, 810 * S, (y + 52) * S], 26 * S, fill=rgba([LAV_XL, '#DFF2EF', '#E4EEF9'][i]))
        draw_text(d, lab, font('head7', 36), 700, y - 2)
        draw_text(d, n, font('head', 38), 520, y - 4)
        d.line([(475 * S, (y + 26) * S), (430 * S, (y + 26) * S)], fill=rgba(LAV), width=5 * S)
        d.polygon([(420 * S, (y + 26) * S), (436 * S, (y + 16) * S), (436 * S, (y + 36) * S)], fill=rgba(LAV))
        draw_text(d, n, font('head', 38), 380, y - 4)
        draw_text(d, 'لم يتغيّر', font('body', 30), 210, y + 2, fill=TUR_D)
    draw_text(d, 'المكعب ومتوازي المستطيلات يشتركان في الأعداد نفسها', font('head7', 36), w / 2, 548)
    finish(im, 'conclusion_transform.png')


def achievement_badge():
    im = canvas(600, 600)
    d = ImageDraw.Draw(im)
    for r, c, a in [(270, GOLD, 70), (240, GOLD, 255), (205, CREAM, 255)]:
        d.ellipse([(300 - r) * S, (300 - r) * S, (300 + r) * S, (300 + r) * S], fill=rgba(c, a))
    sparkle(d, 300, 210, 70, GOLD)
    draw_text(d, 'منقذ مدينة', font('head', 56), 300, 290)
    draw_text(d, 'المجسمات', font('head', 56), 300, 360)
    finish(im, 'badge_city_saver.png')


if __name__ == '__main__':
    title_main(); title_sub()
    bubble('bubble_welcome.png', ['مرحبًا أيها المستكشف!', 'المسني لأحكي لك المهمة'])
    bubble('bubble_story.png', ['ساعدني على اكتشاف أسرار المجسمات!', 'استخدم آلات المختبر،', 'لاحظ وفكّر واستنتج،', 'حتى نعيد الحياة إلى مدينتنا!'], w=880, size=46)
    plate('plate_faces.png', 'كاشف الأوجه', 'لاحظ، ثم اضغط الزر', TUR_D)
    plate('plate_vertices.png', 'كاشف الرؤوس', 'لاحظ، ثم اضغط الزر', LAV)
    plate('plate_edges.png', 'كاشف الأحرف', 'لاحظ، ثم اضغط الزر', SKY_D)
    plate('plate_transform.png', 'آلة التحول السحري', 'اضغط «حوِّل» وراقب', LAV)
    question('question_faces.png', ['لاحظ المكعبين.', 'هل تغيّر الحجم؟', 'ماذا تلاحظ عن عدد الأوجه؟', 'ماذا تستنتج؟'], TUR_D)
    question('question_vertices.png', ['لاحظ الرؤوس في الأسفل والأعلى.', 'ماذا تستنتج؟'], LAV)
    question('question_edges.png', ['لاحظ الألوان الثلاثة.', 'هل اختلف عدد الأحرف؟', 'ماذا تستنتج؟'], SKY_D)
    question('question_transform.png', ['ماذا تغيّر؟', 'ماذا بقي كما هو؟', 'ماذا تستنتج؟'], LAV)
    verify_button()
    small_label('label_detect.png', 'اكشف', TUR_D)
    small_label('label_transform.png', 'حوِّل', LAV)
    box_label('label_training.png', 'النشاط التدريبي', 'تجارب المستكشف الذكي', TUR)
    box_label('label_assessment.png', 'النشاط التقويمي', 'إنقاذ مدينة المجسمات', LAV)
    conclusion_faces(); conclusion_vertices(); conclusion_edges(); conclusion_transform()
    achievement_badge()
    print('images ok')
