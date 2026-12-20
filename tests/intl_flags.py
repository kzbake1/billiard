# 21.12.2026: в международном турнире в сетке рядом с игроком — флаг его страны; в остальных турнирах флагов нет и сетка не меняется. Ожидается «intl_flags ok» и [].
import os,json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""(cat)=>{S.session='c-1';save=()=>{};const C=['Казахстан','Узбекистан','Кыргызстан','Россия','казахстан',' Таджикистан ','Атлантида',''];
  const P=C.map((c,i)=>({id:'f'+i,first:'Игрок',last:['Абдукадиров','Кучкаров','Ураимов','Тутарков','Габдулхаир','Очень-Длинная-Фамилия-Игрока','Неизвестный','Безстраны'][i],name:'x',no:i+1,seed:false,country:c}));
  S.tournaments=S.tournaments.filter(t=>t.id!=='fl1');
  const T={id:'fl1',clubId:'c-1',title:'Флаги',format:'de',playoff:4,bv:4,raceTo:4,status:'live',drawn:true,pub:true,date:'2026-12-21',category:cat,players:P.slice(0,7).concat([P[7]]).slice(0,7),results:{},applications:[]};
  const m=build(T).all.find(x=>x.state==='ready');T.results[m.id]={a:m.a.id,b:m.b.id,sa:4,sb:1,done:true,ts:Date.now()};const m2=build(T).all.find(x=>x.state==='ready');T.results[m2.id]={a:m2.a.id,b:m2.b.id,sa:2,sb:0,live:true,done:false,table:1,ts:Date.now(),start:Date.now()};
  S.tournaments.push(T);location.hash='#t-fl1';UI.tab['fl1']='grid';render()}"""
GEO="""()=>{const rows=[...document.querySelectorAll('.bracket .m .row')];const R=e=>{const r=e.getBoundingClientRect();return [Math.round(r.left*10)/10,Math.round(r.top*10)/10,Math.round(r.width*10)/10,Math.round(r.height*10)/10]};
  const imgs=[...document.querySelectorAll('.bracket .m img.m-fl')];
  return {rows:rows.length,rowH:[...new Set(rows.map(e=>Math.round(e.getBoundingClientRect().height*10)/10))],cards:[...document.querySelectorAll('.bracket .m')].slice(0,12).map(R),
    imgs:imgs.map(i=>({src:i.getAttribute('src'),alt:i.alt,ok:i.complete&&i.naturalWidth>0,w:Math.round(i.getBoundingClientRect().width),h:Math.round(i.getBoundingClientRect().height),pid:i.closest('.row').dataset.pid,dx:Math.round(i.closest('.row').getBoundingClientRect().right-i.getBoundingClientRect().right),inRow:i.getBoundingClientRect().top>=i.closest('.row').getBoundingClientRect().top-.5&&i.getBoundingClientRect().bottom<=i.closest('.row').getBoundingClientRect().bottom+.5})),
    ph:document.querySelectorAll('.bracket .m i.m-fl').length,flCards:document.querySelectorAll('.bracket .m.fl').length,sc:[...document.querySelectorAll('.bracket .m .row .sc')].filter(e=>e.textContent.trim()).map(e=>Math.round(e.closest('.row').getBoundingClientRect().right-e.getBoundingClientRect().right)),
    names:rows.filter(e=>e.dataset.pid).every(e=>{const n=e.querySelector('.n').getBoundingClientRect(),f=e.querySelector('.m-fl');return !f||n.right<=f.getBoundingClientRect().left+.5}),over:document.documentElement.scrollWidth>innerWidth+1}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)[:300]+']' if info!='' else ''))
    for vw,vh,mob in ((1280,900,False),(393,800,True)):
        t=f'{vw}: ';pg=b.new_context(viewport={'width':vw,'height':vh},is_mobile=mob,has_touch=mob).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(900)
        pg.evaluate(SET,'Клубный');pg.wait_for_timeout(500);g0=pg.evaluate(GEO)
        ck(t+'клубный турнир: флагов нет',len(g0['imgs'])==0 and g0['ph']==0 and g0['flCards']==0,[len(g0['imgs']),g0['ph'],g0['flCards']])
        pg.evaluate(SET,'Международный');pg.wait_for_timeout(700);g=pg.evaluate(GEO)
        ck(t+'международный: у карточек колонка флага',g['flCards']>0 and g['flCards']==len(g['cards']) or g['flCards']>=len(g['cards']),g['flCards'])
        by={}
        for i in g['imgs']:by.setdefault(i['pid'],set()).add(i['src'])
        ck(t+'флаги по стране игрока',by.get('f0')=={'/flags/kz.svg'} and by.get('f1')=={'/flags/uz.svg'} and by.get('f2')=={'/flags/kg.svg'} and by.get('f3')=={'/flags/ru.svg'},{k:list(v) for k,v in by.items()})
        ck(t+'страна в любом регистре и с пробелами',by.get('f4')=={'/flags/kz.svg'} and by.get('f5')=={'/flags/tj.svg'},{k:list(v) for k,v in by.items()})
        ck(t+'неизвестная страна — без картинки',('f6' not in by) and g['ph']>0,[list(by.keys()),g['ph']])
        ck(t+'картинки загрузились, 20×15, внутри строки',all(i['ok'] and i['w']==20 and i['h']==15 and i['inRow'] for i in g['imgs']),[i for i in g['imgs'] if not(i['ok'] and i['w']==20 and i['h']==15 and i['inRow'])][:2])
        ck(t+'флаги стоят одной колонкой перед счётом',len(set(i['dx'] for i in g['imgs']))==1,set(i['dx'] for i in g['imgs']))
        ck(t+'имя не заходит на флаг',g['names'])
        ck(t+'счёт остался у правого края',set(g['sc'])==set(g0['sc']) and len(g['sc'])>0,[g['sc'],g0['sc']])
        ck(t+'высота строк и размеры карточек как без флагов',g['rowH']==g0['rowH'] and g['cards']==g0['cards'],[g['rowH'],g0['rowH']])
        ck(t+'страница не шире экрана',not g['over'])
        pg.screenshot(path=f'/tmp/ud/fl_{vw}.jpg',type='jpeg',quality=70)
        pg.context.close()
    print(('intl_flags ok' if not bad else 'INTL_FLAGS FAIL '+'; '.join(bad)),errs);b.close()
