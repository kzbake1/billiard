# Новый вид страниц (макет v5): исходники лежат здесь, сборка вставляет их в index.html между метками Z-CSS и Z-JS.
# Правим z.js / extra.css -> запускаем: python3 tools/zui/build.py  (идемпотентно)
import re,json,sys,os
K=os.path.dirname(os.path.abspath(__file__))+'/';SITE=os.path.join(K,'..','..','index.html')
css=open(K+'base.css').read()+open(K+'extra.css').read()
ic=json.load(open(K+'ic.json'))
js='const ZI='+json.dumps({k:ic[k] for k in ic},ensure_ascii=False)+';\n'+open(K+'z.js').read()
s=open(SITE).read()
# CSS
s=re.sub(r'/\*Z-CSS\*/.*?/\*/Z-CSS\*/\n?','',s,flags=re.S)
i=s.index('</style>');s=s[:i]+'/*Z-CSS*/\n'+css+'\n/*/Z-CSS*/\n'+s[i:]
# JS
s=re.sub(r'/\*Z-JS\*/.*?/\*/Z-JS\*/\n?','',s,flags=re.S)
a='Object.assign(A,CT_ACTS);\nboot();';assert s.count(a)==1
s=s.replace(a,'/*Z-JS*/\n'+js+'\n/*/Z-JS*/\n'+a)
# класс z на body
a="document.body.classList.remove('gonly','sbd','ctb','obs','admv');"
if "classList.toggle('z'" not in s:
    assert s.count(a)==1;s=s.replace(a,a+"document.body.classList.toggle('z',typeof zOn==='function'&&zOn(h));")
# точечные правки прежнего кода под новую вёрстку
for old,new in [("document.querySelector('.pp-hero h1')","document.querySelector('.pp-hero h1,.z-ph h1')"),
    # телефон: значок клуба открывает меню «Профиль клуба / Выйти», как на компьютере (нижней панели кабинета больше нет)
    ("accMenu(){if(innerWidth<=640){","accMenu(){if(false&&innerWidth<=640){")]:
    if new not in s:
        assert s.count(old)==1,old;s=s.replace(old,new)
open(SITE,'w').write(s);print('built',len(css),len(js))
