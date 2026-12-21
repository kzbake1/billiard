# 21.12.2026: «сетка для трансляции» — прозрачный кадр 16:9 со всей сеткой турнира (олимпийка до 16), ссылка #tablo-g-<id>. Ожидается «obs_grid ok» и [].
import os,json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
LIB="""()=>{save=()=>{};const NM=[['Зухриддин','Хашимов','Узбекистан'],['Уалихан','Умбетов','Казахстан'],['Ернар','Чимбаев','Казахстан'],['Айкын','Сулейман','Казахстан'],['Жанибек','Казыбеков','Казахстан'],['Алибек','Омаров','Казахстан'],['Хами','Тажитдинов','Казахстан'],['Жомарт','Бактыбай','Казахстан'],['Руслан','Тнеев','Казахстан'],['Ришат','Касимов','Казахстан'],['Джамалитдин','Кучкаров','Узбекистан'],['Ернар','Болат','Казахстан'],['Арсен','Калыбек уулу','Кыргызстан'],['Ахрор','Хатанов','Узбекистан'],['Нурислам','Жомартхан',''],['Сыймык','Ураимов','Кыргызстан'],['Лишний','Семнадцатый','Казахстан']];
 window.MK=(id,n,o)=>{const T=Object.assign({id,clubId:'c-1',title:'International GABER Cup',discipline:'Московская пирамида',format:'se',bv:4,raceTo:5,status:'live',drawn:true,pub:true,balls:true,date:'2026-12-21',players:NM.slice(0,n).map((x,i)=>({id:id+'_'+i,first:x[0],last:x[1],name:'x',no:i+1,country:x[2]})),results:{},applications:[]},o||{});S.tournaments=S.tournaments.filter(t=>t.id!==id);S.tournaments.push(T);return T};
 window.PLAY=(T,no,sa,sb,o)=>{const m=build(T).all.find(x=>x.no===no);T.results[m.id]=Object.assign({a:m.a.id,b:m.b.id,sa,sb,done:true,ts:Date.now()},o||{});return m.id};
 window.GO=h=>{location.hash=h;render()};
 window.SEE=()=>{const ob=document.querySelector('.ob');const R=e=>{const r=e.getBoundingClientRect();return{l:r.left,r:r.right,t:r.top,b:r.bottom,w:r.width,h:r.height}};const ms=[...document.querySelectorAll('.gb-m')];
  const ov=(a,b)=>a.l<b.r-1&&b.l<a.r-1&&a.t<b.b-1&&b.t<a.b-1;const rs=ms.map(R);let clash=0;for(let i=0;i<rs.length;i++)for(let j=i+1;j<rs.length;j++)if(ov(rs[i],rs[j]))clash++;
  const all=[...document.querySelectorAll('.gb-m,.gb-tt,.gb-rd')].map(R);
  return {ob:!!ob,n:ms.length,title:(document.querySelector('.gb-tx b')||{}).textContent,org:(document.querySelector('.gb-tx span')||{}).textContent,rounds:[...document.querySelectorAll('.gb-rd')].map(e=>e.textContent),
   m:ms.map(e=>({no:e.querySelector('.gb-no').textContent,cls:e.className.replace('gb-m ','').trim(),rows:[...e.querySelectorAll('.gb-r')].map(r=>[r.querySelector('.gb-n').textContent,r.querySelector('.gb-s').textContent,r.classList.contains('w')?1:0,(r.querySelector('img.gb-f')||{getAttribute:()=>''}).getAttribute('src')])})),
   clash,inframe:all.every(q=>q.l>=-0.5&&q.r<=innerWidth+0.5&&q.t>=-0.5&&q.b<=innerHeight+0.5),cut:[...document.querySelectorAll('.gb-n')].filter(n=>n.scrollWidth>n.clientWidth+1).map(n=>n.textContent),
   bg:getComputedStyle(document.body).backgroundColor,hdr:(h=>!!h&&getComputedStyle(h).display!=='none')(document.querySelector('body>header')),logo:!!document.querySelector('.gb-lg svg'),lines:(document.querySelector('.gb-ln path')||{getAttribute:()=>''}).getAttribute('d').length}}}"""
res=[]
def ck(n,ok,info=''):res.append((n,bool(ok),info))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    for vw,vh in ((1920,1080),(1280,720)):
        t=f'{vw}: ';pg=b.new_context(viewport={'width':vw,'height':vh}).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html#tablo-g-gg16');pg.wait_for_timeout(900);pg.evaluate(LIB)
        def ev(js,arg=None):
            r=pg.evaluate(js,arg) if arg is not None else pg.evaluate(js);pg.wait_for_timeout(150);return r
        see=lambda:ev("()=>SEE()")
        # 16 участников, ни одной встречи
        ev("()=>{MK('gg16',16);GO('#tablo-g-gg16')}");g=see()
        ck(t+'16 участников: 15 встреч, 4 раунда, название и организатор',g['n']==15 and g['rounds']==['1/8 финала','1/4 финала','1/2 финала','Финал'] and g['title']=='International GABER Cup' and bool(g['org']),[g['n'],g['rounds'],g['title'],g['org']])
        ck(t+'первая пара по жеребьёвке №1 — №16, полные имена',g['m'][0]['rows'][0][0]=='Зухриддин Хашимов' and g['m'][0]['rows'][1][0]=='Сыймык Ураимов',g['m'][0])
        ck(t+'номера встреч 1…15',[m['no'] for m in g['m']]==[str(i) for i in range(1,16)],[m['no'] for m in g['m']])
        ck(t+'флаги: Узбекистан, Кыргызстан, Казахстан; без страны — без флага',g['m'][0]['rows'][0][3]=='/flags/uz.svg' and g['m'][0]['rows'][1][3]=='/flags/kg.svg' and any(r[0]=='Нурислам Жомартхан' and r[3]=='' for m in g['m'] for r in m['rows']),g['m'][0])
        ck(t+'все имена помещаются целиком, карточки не налезают и в кадре',g['cut']==[] and g['clash']==0 and g['inframe'],[g['cut'],g['clash'],g['inframe']])
        ck(t+'прозрачный фон, шапки сайта нет, логотип в плашке, линии есть',g['bg'] in('rgba(0, 0, 0, 0)','transparent') and not g['hdr'] and g['logo'] and g['lines']>100,[g['bg'],g['hdr'],g['logo'],g['lines']])
        ck(t+'до начала встреч счёта нет, будущие раунды пустые',all(r[1]=='' for m in g['m'] for r in m['rows']) and g['m'][8]['cls']=='tbd' and g['m'][14]['cls']=='tbd fin',[g['m'][8],g['m'][14]['cls']])
        # идёт встреча, потом сыграна — победитель переходит дальше
        ev("()=>{const T=tById('gg16');const m=build(T).all.find(x=>x.no===1);T.results[m.id]={a:m.a.id,b:m.b.id,sa:3,sb:1,live:true,done:false,table:1,ts:Date.now(),start:Date.now()};render()}");g=see()
        ck(t+'идёт встреча №1: красная рамка, счёт 3 и 1',g['m'][0]['cls']=='live' and [r[1] for r in g['m'][0]['rows']]==['3','1'],g['m'][0])
        if vw==1920:pg.screenshot(path='/tmp/ud/gb_live.jpg',type='jpeg',quality=70)
        ev("()=>{const T=tById('gg16');PLAY(T,1,5,3);PLAY(T,2,2,5);render()}");g=see()
        ck(t+'сыграна №1: победитель отмечен, счёт 5 и 3',g['m'][0]['cls']=='done' and g['m'][0]['rows'][0][1:3]==['5',1] and g['m'][0]['rows'][1][1:3]==['3',0],g['m'][0])
        ck(t+'победители №1 и №2 встали в №9',g['m'][8]['rows'][0][0]=='Зухриддин Хашимов' and g['m'][8]['rows'][1][0]!='' and g['m'][8]['cls']=='next',g['m'][8])
        # весь турнир до конца
        ev("()=>{const T=tById('gg16');for(let k=0;k<20;k++){const m=build(T).all.find(x=>x.state==='ready');if(!m)break;T.results[m.id]={a:m.a.id,b:m.b.id,sa:5,sb:k%5,done:true,ts:Date.now()}}render()}");g=see()
        ck(t+'турнир сыгран до конца: все 15 встреч со счётом, у финала победитель',all(m['cls'].startswith('done') for m in g['m']) and g['m'][14]['rows'][0][2]+g['m'][14]['rows'][1][2]==1 and g['cut']==[],[m['cls'] for m in g['m']])
        if vw==1920:pg.screenshot(path='/tmp/ud/gb_done.jpg',type='jpeg',quality=70)
        # техническое поражение
        ev("()=>{const T=MK('gtp',4);const m=build(T).all[0];T.results[m.id]={a:m.a.id,b:m.b.id,sa:0,sb:0,tp:'a',done:true,ts:Date.now()};GO('#tablo-g-gtp')}");g=see()
        ck(t+'техническое поражение: «ТП» у проигравшего, победитель отмечен',g['m'][0]['rows'][0][1]=='ТП' and g['m'][0]['rows'][1][2]==1,g['m'][0])
        # размеры поменьше и не степень двойки
        for n,exp_m,exp_r in ((8,7,3),(4,3,2),(2,1,1),(12,15,4),(5,7,3)):
            ev("n=>{MK('gs'+n,n);GO('#tablo-g-gs'+n)}",n);g=see()
            ck(t+f'{n} участников: {exp_m} встреч, {exp_r} раунд(а), всё в кадре без наложений',g['n']==exp_m and len(g['rounds'])==exp_r and g['clash']==0 and g['inframe'] and g['cut']==[],[g['n'],g['rounds'],g['clash'],g['inframe'],g['cut']])
            if n==12:ck(t+'12 участников: у пропускающих круг — «без соперника»',sum(1 for m in g['m'] for r in m['rows'] if r[0]=='без соперника')==4,[m['rows'] for m in g['m'][:8]])
            if vw==1920 and n in(8,12):pg.screenshot(path=f'/tmp/ud/gb_{n}.jpg',type='jpeg',quality=70)
        # матч за 3-е место
        ev("()=>{const T=MK('g3',8,{third:true});GO('#tablo-g-g3')}");g=see()
        ck(t+'матч за 3-е место: отдельная карточка с подписью, без наложений',g['n']==8 and 'За 3-е место' in g['rounds'] and g['clash']==0 and g['inframe'],[g['n'],g['rounds'],g['clash']])
        if vw==1920:pg.screenshot(path='/tmp/ud/gb_3p.jpg',type='jpeg',quality=70)
        # длинное имя и длинное название
        ev("()=>{const T=MK('gl',8,{title:'Открытый республиканский турнир по московской пирамиде памяти заслуженного тренера Республики Казахстан — финальный этап сезона 2026 года, город Алматы'});T.players[0].first='Абдурахмангаджи';T.players[0].last='Константинопольский-Задунайский';GO('#tablo-g-gl')}");g=see()
        ck(t+'очень длинное имя ужимается и обрезается внутри карточки, название — внутри кадра',g['inframe'] and g['clash']==0,[g['inframe'],g['cut']])
        # когда кадра нет
        for nm,js in (('турнир не начат',"()=>{MK('gr',8,{status:'reg',drawn:false});GO('#tablo-g-gr')}"),('17 участников',"()=>{MK('g17',17);GO('#tablo-g-g17')}"),('двойное выбывание',"()=>{MK('gde',8,{format:'de',playoff:4});GO('#tablo-g-gde')}"),('круговая',"()=>{MK('grr',5,{format:'rr'});GO('#tablo-g-grr')}"),('нет такого турнира',"()=>GO('#tablo-g-nope')")):
            ev(js);g=see();ck(t+nm+' — пустой прозрачный кадр без ошибок',g['ob'] and g['n']==0,g['n'])
        # вредный текст
        ev("()=>{window.__h=0;const T=MK('gx',4,{title:'<img src=x onerror=__h=1>'});T.players[0].first='<b onmouseover=__h=1>Имя';T.players[1].country='\"><img src=x onerror=__h=1>';GO('#tablo-g-gx')}");pg.wait_for_timeout(200)
        h=ev("()=>({h:window.__h,bad:document.querySelectorAll('.gb-tx img,.gb-n b,.gb-n img').length})");ck(t+'код в названии, имени и стране не выполняется',h['h']==0 and h['bad']==0,h)
        # табло стола и анимация логотипа не задеты
        ev("()=>{const T=tById('gs8');const m=build(T).all[0];T.results[m.id]={a:m.a.id,b:m.b.id,sa:1,sb:0,live:true,done:false,table:3,ts:Date.now(),start:Date.now()};GO('#tablo-c-1-3')}")
        r=ev("()=>({card:!!document.querySelector('.ob-c'),gb:document.querySelectorAll('.gb-m').length})");ck(t+'табло стола по-прежнему работает',r['card'] and r['gb']==0,r)
        ev("()=>{GO('#tablo-g-gs8');obsAnim()}");r=ev("()=>({an:document.querySelectorAll('.an').length,n:document.querySelectorAll('.gb-m').length})");ck(t+'на кадре сетки анимация табло не запускается',r['an']==0 and r['n']==7,r)
        pg.context.close()
    # окно «Табло для трансляции»: строка со ссылкой на сетку
    pg=b.new_context(viewport={'width':1280,'height':800}).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(900);pg.evaluate(LIB)
    pg.evaluate("()=>{S.session='c-1';window.__cp=null;try{Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{window.__cp=t;return Promise.resolve()}},configurable:true})}catch(e){};const T=MK('gw',8);CUR={T,b:build(T)};openModal(obsLinksHTML(T))}");pg.wait_for_timeout(250)
    r=pg.evaluate("()=>{const g=document.querySelector('#modal .obs-g');return{row:!!g,first:g&&g.compareDocumentPosition(document.querySelector('#modal .obs-l'))&4?1:0,btn:!!(g&&g.querySelector('[data-act=obsGridCopy]')),wa:(g&&g.querySelector('a[href*=\"wa.me\"]')||{href:''}).href.includes(encodeURIComponent('#tablo-g-gw')),tables:document.querySelectorAll('#modal .obs-l .obs-r').length}}")
    ck('окно: строка «Сетка турнира» стоит над столами, есть «Скопировать ссылку» и WhatsApp',r['row'] and r['first'] and r['btn'] and r['wa'] and r['tables']>0,r)
    pg.evaluate("()=>document.querySelector('#modal [data-act=obsGridCopy]').click()");pg.wait_for_timeout(250);cp=pg.evaluate("()=>window.__cp")
    ck('окно: в скопированном тексте ссылка #tablo-g-<турнир> и размер 1920×1080',bool(cp) and '/#tablo-g-gw' in cp and '1920' in cp and '1080' in cp,(cp or '')[:160])
    pg.evaluate("()=>{closeModal();const T=MK('gw2',8,{format:'de',playoff:4});CUR={T,b:build(T)};openModal(obsLinksHTML(T))}");pg.wait_for_timeout(250)
    r=pg.evaluate("()=>{const g=document.querySelector('#modal .obs-g');return{row:!!g,btn:!!(g&&g.querySelector('[data-act=obsGridCopy]')),txt:g?g.textContent:''}}")
    ck('окно: для другой сетки — пояснение вместо ссылки',r['row'] and not r['btn'] and 'до 16 участников' in r['txt'],r)
    pg.context.close();b.close()
bad=[(n,i) for n,ok,i in res if not ok]
print(('obs_grid ok' if not bad else 'OBS_GRID FAIL '+'; '.join(n+' ['+json.dumps(i,ensure_ascii=False)[:340]+']' for n,i in bad)),errs)
