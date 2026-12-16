# جدول عناصر المشهد وإجراءاتها في MyWebAR

كل صف عنصر مستقل في المحرر. الوحدات بالمتر، والدوران حول المحور Y بالدرجات. الرابط الكامل لكل ملف = الرابط الأساسي (من أداة التجهيز) + مسار الملف.

عند إضافة أي نموذج GLB تضيف MyWebAR تلقائيًا إجراء «Play 3D Animation On Start»؛ أبقه فقط حيث يذكره الجدول، واحذفه من الأزرار ومن `transform_model`.

| # | المعرّف (id) | الاسم في المحرر | الملف | الموقع x, y, z (م) | الدوران Y° | الحجم | الظهور في البداية | الإجراءات (مصدر الحدث = هذا العنصر) |
|---|---|---|---|---|---|---|---|---|
| 1 | `lab_floor` | أرضية المختبر | `assets/models/lab_floor.glb` | 0, 0, 0 | 0 | مقياس 1 | ظاهر | — |
| 2 | `lab_wall` | جدار المختبر | `assets/models/lab_wall.glb` | 0, 0, 0 | 0 | مقياس 1 | ظاهر | — |
| 3 | `title_main` | عنوان: مختبر المجسمات السحري | `assets/img/title_main.png` | 0, 1.42, -1.12 | 0 | عرض 1.15 م | ظاهر | — |
| 4 | `title_sub` | عنوان فرعي: اكتشف، فكّر، استنتج | `assets/img/title_sub.png` | 0, 1.24, -1.11 | 0 | عرض 0.56 م | ظاهر | — |
| 5 | `robot_lammah` | الروبوت لمّاح | `assets/models/robot_lammah.glb` | 1, 0, 0.42 | -40 | مقياس 1 | ظاهر | Play 3D Model Animation On Start → index 0 (loop)<br>Hide Object On Click → `bubble_welcome`<br>Show Object On Click → `bubble_story` |
| 6 | `bubble_welcome` | فقاعة ترحيب صغيرة | `assets/img/bubble_welcome.png` | 0.86, 0.66, 0.46 | -25 | عرض 0.34 م | ظاهر | Hide Object On Click → `bubble_welcome`<br>Show Object On Click → `bubble_story` |
| 7 | `bubble_story` | فقاعة قصة المهمة (مخفية) | `assets/img/bubble_story.png` | 0.8, 0.74, 0.46 | -25 | عرض 0.44 م | **مخفي** | Hide Object On Click → `bubble_story`<br>Show Object On Click → `bubble_welcome` |
| 8 | `machine_faces` | كاشف الأوجه – الآلة | `assets/models/machine_faces.glb` | -0.82, 0, -0.1 | 42 | مقياس 1 | ظاهر | — |
| 9 | `cube_small` | مكعب صغير | `assets/models/cube_small.glb` | -0.696, 0.062, -0.171 | 42 | مقياس 1 | ظاهر | Play 3D Model Animation On Start → index 0 (loop)<br>Play/Pause Animation On Click → على `cube_small`، index 1 (loop) |
| 10 | `cube_large` | مكعب كبير | `assets/models/cube_large.glb` | -0.9, 0.062, -0.055 | 42 | مقياس 1 | ظاهر | Play 3D Model Animation On Start → index 0 (loop)<br>Play/Pause Animation On Click → على `cube_large`، index 1 (loop) |
| 11 | `btn_faces` | كاشف الأوجه – زر الكشف | `assets/models/button_detect.glb` | -0.582, 0.035, 0.164 | 42 | مقياس 1 | ظاهر | Play/Pause Animation On Click → على `btn_faces`، index 0<br>Play/Pause Animation On Click → على `cube_small`، index 1 (loop)<br>Play/Pause Animation On Click → على `cube_large`، index 1 (loop)<br>Show Object On Click → `question_faces`<br>Show Object On Click → `verify_faces` |
| 12 | `label_btn_faces` | كاشف الأوجه – كلمة «اكشف» | `assets/img/label_detect.png` | -0.562, 0.13, 0.186 | 42 | عرض 0.12 م | ظاهر | Play/Pause Animation On Click → على `btn_faces`، index 0<br>Play/Pause Animation On Click → على `cube_small`، index 1 (loop)<br>Play/Pause Animation On Click → على `cube_large`، index 1 (loop)<br>Show Object On Click → `question_faces`<br>Show Object On Click → `verify_faces` |
| 13 | `plate_faces` | كاشف الأوجه – اللوحة | `assets/img/plate_faces.png` | -1.021, 0.66, -0.323 | 42 | عرض 0.42 م | ظاهر | — |
| 14 | `verify_faces` | كاشف الأوجه – زر «تحقّق» (مخفي) | `assets/img/btn_verify.png` | -0.994, 0.545, -0.293 | 42 | عرض 0.24 م | **مخفي** | Hide Object On Click → `question_faces`<br>Show Object On Click → `conclusion_faces`<br>Hide Object On Click → `verify_faces` |
| 15 | `question_faces` | كاشف الأوجه – بطاقة الأسئلة (مخفية) | `assets/img/question_faces.png` | -1.021, 0.9, -0.323 | 42 | عرض 0.44 م | **مخفي** | — |
| 16 | `conclusion_faces` | كاشف الأوجه – الاستنتاج المصوّر (مخفي) | `assets/img/conclusion_faces.png` | -1.027, 0.95, -0.33 | 42 | عرض 0.44 م | **مخفي** | — |
| 17 | `machine_vertices` | كاشف الرؤوس – الآلة | `assets/models/machine_vertices.glb` | -0.45, 0, -0.84 | 14 | مقياس 1 | ظاهر | — |
| 18 | `pyramid_square` | هرم ذو قاعدة مربعة | `assets/models/pyramid_square.glb` | -0.45, 0.062, -0.84 | 14 | مقياس 1 | ظاهر | Play 3D Model Animation On Start → index 0 (loop)<br>Play/Pause Animation On Click → على `pyramid_square`، index 1 (loop) |
| 19 | `btn_vertices` | كاشف الرؤوس – زر الكشف | `assets/models/button_detect.glb` | -0.383, 0.035, -0.573 | 14 | مقياس 1 | ظاهر | Play/Pause Animation On Click → على `btn_vertices`، index 0<br>Play/Pause Animation On Click → على `pyramid_square`، index 1 (loop)<br>Show Object On Click → `question_vertices`<br>Show Object On Click → `verify_vertices` |
| 20 | `label_btn_vertices` | كاشف الرؤوس – كلمة «اكشف» | `assets/img/label_detect.png` | -0.376, 0.13, -0.544 | 14 | عرض 0.12 م | ظاهر | Play/Pause Animation On Click → على `btn_vertices`، index 0<br>Play/Pause Animation On Click → على `pyramid_square`، index 1 (loop)<br>Show Object On Click → `question_vertices`<br>Show Object On Click → `verify_vertices` |
| 21 | `plate_vertices` | كاشف الرؤوس – اللوحة | `assets/img/plate_vertices.png` | -0.503, 0.66, -1.053 | 14 | عرض 0.42 م | ظاهر | — |
| 22 | `verify_vertices` | كاشف الرؤوس – زر «تحقّق» (مخفي) | `assets/img/btn_verify.png` | -0.494, 0.545, -1.015 | 14 | عرض 0.24 م | **مخفي** | Hide Object On Click → `question_vertices`<br>Show Object On Click → `conclusion_vertices`<br>Hide Object On Click → `verify_vertices` |
| 23 | `question_vertices` | كاشف الرؤوس – بطاقة الأسئلة (مخفية) | `assets/img/question_vertices.png` | -0.503, 0.9, -1.053 | 14 | عرض 0.44 م | **مخفي** | — |
| 24 | `conclusion_vertices` | كاشف الرؤوس – الاستنتاج المصوّر (مخفي) | `assets/img/conclusion_vertices.png` | -0.506, 0.95, -1.063 | 14 | عرض 0.44 م | **مخفي** | — |
| 25 | `machine_edges` | كاشف الأحرف – الآلة | `assets/models/machine_edges.glb` | 0.5, 0, -0.8 | -16 | مقياس 1 | ظاهر | — |
| 26 | `cube_edges` | مكعب (أحرف) | `assets/models/cube_edges.glb` | 0.692, 0.062, -0.745 | -16 | مقياس 1 | ظاهر | Play 3D Model Animation On Start → index 0 (loop)<br>Play/Pause Animation On Click → على `cube_edges`، index 1 (loop) |
| 27 | `cuboid_edges` | متوازي مستطيلات (أحرف) | `assets/models/cuboid_edges.glb` | 0.356, 0.062, -0.841 | -16 | مقياس 1 | ظاهر | Play 3D Model Animation On Start → index 0 (loop)<br>Play/Pause Animation On Click → على `cuboid_edges`، index 1 (loop) |
| 28 | `btn_edges` | كاشف الأحرف – زر الكشف | `assets/models/button_detect.glb` | 0.435, 0.035, -0.574 | -16 | مقياس 1 | ظاهر | Play/Pause Animation On Click → على `btn_edges`، index 0<br>Play/Pause Animation On Click → على `cube_edges`، index 1 (loop)<br>Play/Pause Animation On Click → على `cuboid_edges`، index 1 (loop)<br>Show Object On Click → `question_edges`<br>Show Object On Click → `verify_edges` |
| 29 | `label_btn_edges` | كاشف الأحرف – كلمة «اكشف» | `assets/img/label_detect.png` | 0.427, 0.13, -0.545 | -16 | عرض 0.12 م | ظاهر | Play/Pause Animation On Click → على `btn_edges`، index 0<br>Play/Pause Animation On Click → على `cube_edges`، index 1 (loop)<br>Play/Pause Animation On Click → على `cuboid_edges`، index 1 (loop)<br>Show Object On Click → `question_edges`<br>Show Object On Click → `verify_edges` |
| 30 | `plate_edges` | كاشف الأحرف – اللوحة | `assets/img/plate_edges.png` | 0.547, 0.66, -0.963 | -16 | عرض 0.42 م | ظاهر | — |
| 31 | `verify_edges` | كاشف الأحرف – زر «تحقّق» (مخفي) | `assets/img/btn_verify.png` | 0.536, 0.545, -0.925 | -16 | عرض 0.24 م | **مخفي** | Hide Object On Click → `question_edges`<br>Show Object On Click → `conclusion_edges`<br>Hide Object On Click → `verify_edges` |
| 32 | `question_edges` | كاشف الأحرف – بطاقة الأسئلة (مخفية) | `assets/img/question_edges.png` | 0.547, 0.9, -0.963 | -16 | عرض 0.44 م | **مخفي** | — |
| 33 | `conclusion_edges` | كاشف الأحرف – الاستنتاج المصوّر (مخفي) | `assets/img/conclusion_edges.png` | 0.55, 0.95, -0.973 | -16 | عرض 0.44 م | **مخفي** | — |
| 34 | `machine_transform` | آلة التحول السحري – المنصة | `assets/models/machine_transform.glb` | 0, 0, 0.05 | 0 | مقياس 1 | ظاهر | — |
| 35 | `transform_model` | مكعب يتحول إلى متوازي مستطيلات | `assets/models/transform_cube_to_cuboid.glb` | 0, 0.083, 0.05 | 0 | مقياس 1 | ظاهر | — |
| 36 | `btn_transform` | آلة التحول – زر «حوِّل» | `assets/models/button_transform.glb` | 0, 0.04, 0.46 | 0 | مقياس 1 | ظاهر | Play/Pause Animation On Click → على `btn_transform`، index 0<br>Play/Pause Animation On Click → على `transform_model`، index 0 (loop)<br>Show Object On Click → `question_transform`<br>Show Object On Click → `verify_transform` |
| 37 | `label_btn_transform` | آلة التحول – كلمة «حوِّل» | `assets/img/label_transform.png` | 0, 0.14, 0.5 | 0 | عرض 0.13 م | ظاهر | Play/Pause Animation On Click → على `btn_transform`، index 0<br>Play/Pause Animation On Click → على `transform_model`، index 0 (loop)<br>Show Object On Click → `question_transform`<br>Show Object On Click → `verify_transform` |
| 38 | `plate_transform` | آلة التحول – اللوحة | `assets/img/plate_transform.png` | 0, 0.47, -0.4 | 0 | عرض 0.4 م | ظاهر | — |
| 39 | `verify_transform` | آلة التحول – زر «تحقّق» (مخفي) | `assets/img/btn_verify.png` | 0, 0.6, -0.42 | 0 | عرض 0.22 م | **مخفي** | Hide Object On Click → `question_transform`<br>Show Object On Click → `conclusion_transform`<br>Hide Object On Click → `verify_transform` |
| 40 | `question_transform` | آلة التحول – بطاقة الأسئلة (مخفية) | `assets/img/question_transform.png` | 0, 0.8, -0.45 | 0 | عرض 0.4 م | **مخفي** | — |
| 41 | `conclusion_transform` | آلة التحول – الاستنتاج المصوّر (مخفي) | `assets/img/conclusion_transform.png` | 0, 0.86, -0.46 | 0 | عرض 0.42 م | **مخفي** | — |
| 42 | `box_training` | صندوق النشاط التدريبي | `assets/models/box_training.glb` | -0.42, 0, 0.8 | 12 | مقياس 1 | ظاهر | Play 3D Model Animation On Start → index 0 (loop)<br>Open Webpage On Click → `{{BASE_URL}}/training/index.html` |
| 43 | `label_training` | لوحة: النشاط التدريبي | `assets/img/label_training.png` | -0.42, 0.42, 0.82 | 12 | عرض 0.34 م | ظاهر | Open Webpage On Click → `{{BASE_URL}}/training/index.html` |
| 44 | `box_assessment` | صندوق النشاط التقويمي | `assets/models/box_assessment.glb` | 0.42, 0, 0.8 | -12 | مقياس 1 | ظاهر | Play 3D Model Animation On Start → index 0 (loop)<br>Open Webpage On Click → `{{BASE_URL}}/assessment/index.html` |
| 45 | `label_assessment` | لوحة: النشاط التقويمي | `assets/img/label_assessment.png` | 0.42, 0.45, 0.82 | -12 | عرض 0.34 م | ظاهر | Open Webpage On Click → `{{BASE_URL}}/assessment/index.html` |
