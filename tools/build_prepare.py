import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import json
tpl=json.load(open(ROOT + '/mywebar_magic_lab_TEMPLATE.json',encoding='utf-8'))
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prepare_project.src.html'),encoding='utf-8').read()
s=s.replace('/*TEMPLATE_JSON*/', json.dumps(tpl,ensure_ascii=False).replace('</','<\\/'))
open(ROOT + '/prepare_project.html','w',encoding='utf-8').write(s)
print('ok', len(s))
