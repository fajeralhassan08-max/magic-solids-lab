# أدوات توليد الملفات (اختياري)

تعيد هذه السكربتات بناء ملفات المشروع إذا أردت تعديلها برمجيًا (تحتاج Python 3 مع numpy وPillow المبني بدعم raqm).

| الأمر | ما يفعله |
|---|---|
| `python3 build_models.py ../assets/models` | يبني نماذج GLB كلها (المجسمات وحركاتها، الآلات، الروبوت، الصندوقان، الأرضية، الجدار) |
| `python3 make_images.py ../assets/img` | يبني صور PNG العربية |
| `python3 build_template.py` | يبني `mywebar_magic_lab_TEMPLATE.json` (المواقع والإجراءات) |
| `python3 build_prepare.py` | يضمّن القالب داخل `prepare_project.html` ليعمل دون إنترنت |
| `python3 gen_elements_md.py` | يبني جدول العناصر والإجراءات في `docs/` |
