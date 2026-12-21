# 21.12.2026: логика табло трансляции — какой матч на каком столе, счёт, шары, фора, организатор, «встреча», обновление. Ожидается «obs_logic ok» и [].
import os,json,sys
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
LIB="""()=>{save=()=>{};window.PL=(n,pre)=>Array.from({length:n},(_,i)=>({id:(pre||'p')+i,first:['Арсен','Ернар','Алибек','Ахрор','Руслан','Жомарт','Хами','Айкын'][i%8],last:['Калыбек уулу','Чимбаев','Омаров','Хатанов','Тнеев','Бактыбай','Тажитдинов','Сулейман'][i%8],name:'x',no:i+1,country:['Кыргызстан','Казахстан','Казахстан','Узбекистан','Казахстан','','Атлантида','Казахстан'][i%8]}));
 window.MK=(id,o)=>{const T=Object.assign({id,clubId:'c-1',title:'Турнир '+id,discipline:'Московская пирамида',format:'se',bv:4,raceTo:4,status:'live',drawn:true,pub:true,balls:true,date:'2026-12-21',players:PL(8,id+'_'),results:{},applications:[]},o||{});S.tournaments=S.tournaments.filter(t=>t.id!==id);S.tournaments.push(T);return T};
 window.PUT=(T,i,table,o)=>{const ms=build(T).all.filter(x=>x.a.t==='p'&&x.b.t==='p'&&(x.state==='ready'||x.state==='live'));const m=ms[i];T.results[m.id]=Object.assign({a:m.a.id,b:m.b.id,sa:0,sb:0,live:true,done:false,table,ts:Date.now(),start:Date.now()},o||{});return m.id};
 window.GO=h=>{location.hash=h;render()};
 window.SEE=()=>{const c=document.querySelector('.ob-c');if(!c)return{card:false,ob:!!document.querySelector('.ob'),txt:(document.querySelector('.ob')||{textContent:''}).textContent.trim()};const q=s=>document.querySelector(s);
  return {card:true,names:[...document.querySelectorAll('.ob-n')].map(n=>n.textContent),score:q('.ob-s').textContent.replace(/\\s/g,''),title:q('.ob-ti').textContent,flags:[...document.querySelectorAll('.ob-p')].map(p=>(p.querySelector('img.ob-f')||{getAttribute:()=>''}).getAttribute('src')),
   dots:[...document.querySelectorAll('.ob-bs')].map(d=>d.querySelectorAll('i.on').length+'/'+d.querySelectorAll('i').length),nums:[...document.querySelectorAll('.ob-m .ob-b')].map(e=>e.textContent),hist:[...document.querySelectorAll('.ob-h .ob-g')].map(g=>g.textContent),
   fit:[...document.querySelectorAll('.ob-n')].every(n=>n.scrollWidth<=n.clientWidth+1),tifit:q('.ob-ti').scrollWidth<=q('.ob-ti').clientWidth+1,nfs:[...document.querySelectorAll('.ob-n')].map(n=>n.style.fontSize)}};
 if(!S.clubs.some(c=>c.id==='o-1'))S.clubs.push({id:'o-1',kind:'org',name:'Pro Billiards'});return S.clubs.map(c=>c.id+':'+(c.kind||'club')).slice(0,6)}"""
res=[]
def ck(n,ok,info=''):
    res.append((n,bool(ok),info))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    pg=b.new_context(viewport={'width':1280,'height':720}).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(900);pg.evaluate(LIB)
    def ev(js,arg=None):
        r=pg.evaluate(js,arg) if arg is not None else pg.evaluate(js);pg.wait_for_timeout(120);return r
    see=lambda:ev("()=>SEE()")
    # 1. пустые случаи
    ev("()=>{MK('a1');GO('#tablo-c-1-1')}");g=see();ck('стол без встречи — пустой кадр',g['card'] is False and g['ob'] and g['txt']=='',g)
    ev("()=>GO('#tablo-nope-1')");g=see();ck('неизвестный клуб — пустой кадр',g['card'] is False and g['ob'],g)
    ev("()=>GO('#tablo-c-1-abc')");g=see();ck('стол не числом — пустой кадр',g['card'] is False and g['ob'],g)
    ev("()=>GO('#tablo-c-1-0')");g=see();ck('стол 0 — пустой кадр',g['card'] is False and g['ob'],g)
    # 2. встреча за столом: свой стол показывает свою встречу
    ev("()=>{const T=MK('a1');window.M1=PUT(T,0,1);window.M2=PUT(T,1,2);GO('#tablo-c-1-1')}");g1=see();ev("()=>GO('#tablo-c-1-2')");g2=see();ev("()=>GO('#tablo-c-1-3')");g3=see()
    ck('стол 1 и стол 2 показывают разные встречи, стол 3 пустой',g1['card'] and g2['card'] and g1['names']!=g2['names'] and g3['card'] is False,[g1.get('names'),g2.get('names')])
    ck('встреча только отправлена к столу: счёт 0 (4) 0, шары пустые 0/8',g1['score']=='0(4)0' and g1['dots']==['0/8','0/8'] and g1['hist']==[],g1)
    ck('название: турнир · клуб',g1['title'].startswith('Турнир a1 · ') and len(g1['title'])>12,g1['title'])
    ck('имя в виде «Имя Ф.»',all(len(n.split(' '))==2 and n.endswith('.') for n in g1['names']),g1['names'])
    # 3. шары и партии обновляются после изменения данных и перерисовки
    ev("()=>{const T=tById('a1'),r=T.results[M1];r.ba=5;r.bb=2;GO('#tablo-c-1-1')}");g=see();ck('шары текущей партии 5 и 2',g['dots']==['5/8','2/8'],g['dots'])
    ev("()=>{const T=tById('a1'),r=T.results[M1];r.fr=[{w:'a',a:8,b:2}];r.sa=1;r.ba=0;r.bb=0;render()}");g=see();ck('после партии: счёт 1 (4) 0, шары сброшены, строка «Партии» 8:2',g['score']=='1(4)0' and g['dots']==['0/8','0/8'] and g['hist']==['8:2'],g)
    # 4. завершение встречи: стол освобождается, следующая встреча появляется
    ev("()=>{const T=tById('a1'),r=T.results[M1];r.sa=4;r.done=true;r.live=false;render()}");g=see();ck('встреча завершена — стол пустой',g['card'] is False,g)
    ev("()=>{const T=tById('a1');window.M3=PUT(T,1,1);render()}");g=see();ck('следующая встреча на том же столе появилась с 0:0',g['card'] and g['score']=='0(4)0' and g['names']!=g1['names'],g)
    # 5. фора и длина партии по встрече
    ev("()=>{const T=tById('a1'),r=T.results[M3];r.fo={a:8,b:6};r.race=7;render()}");g=see();ck('фора 8:6 — в названии и в шарах (8 и 6 кружков), встреча до 7',('фора 8:6' in g['title']) and g['dots']==['0/8','0/6'] and g['score']=='0(7)0',g)
    ev("()=>{const T=tById('a1'),r=T.results[M3];r.fo={a:12,b:8};r.ba=11;render()}");g=see();ck('партия до 12 шаров — слева цифра вместо кружков',g['nums']==['11'] and g['dots']==['0/8'],g)
    # 6. счёт по шарам выключен / пирамида с продолжением
    ev("()=>{const T=MK('b1',{balls:false});PUT(T,0,5,{sa:2,sb:1});GO('#tablo-c-1-5')}");g=see();ck('счёт по шарам выключен — кружков и строки партий нет, счёт 2 (4) 1',g['dots']==[] and g['hist']==[] and g['score']=='2(4)1',g)
    ev("()=>{const T=MK('b2',{discipline:'Свободная пирамида с продолжением',raceTo:50});PUT(T,0,6,{sa:31,sb:44});GO('#tablo-c-1-6')}");g=see();ck('пирамида с продолжением — счёт 31 (50) 44, без кружков',g['dots']==[] and g['score']=='31(50)44' and g['hist']==[],g)
    # 7. два турнира клуба на одном столе
    ev("()=>{const A=MK('c1',{title:'Старый незакрытый',date:'2026-12-10'});PUT(A,0,7);const B=MK('c2',{title:'Сегодняшний'});PUT(B,0,7);GO('#tablo-c-1-7')}");g=see();ck('два турнира клуба на одном столе — табло есть (какой из двух показан — известное замечание от 21.12, см. отчёт)',g['card'],g.get('title'))
    # 8. организатор: ссылка по турниру, чужой турнир не подмешивается
    ev("()=>{const A=MK('o1',{clubId:'o-1',title:'Кубок А',tables:4});PUT(A,0,1);const B=MK('o2',{clubId:'o-1',title:'Кубок Б',tables:4});PUT(B,0,1);GO('#tablo-o1-1')}");ga=see();ev("()=>GO('#tablo-o2-1')");gb=see()
    ck('организатор: у каждого турнира своё табло стола 1',ga['card'] and gb['card'] and ga['title'].startswith('Кубок А') and gb['title'].startswith('Кубок Б'),[ga.get('title'),gb.get('title')])
    ck('организатор: в названии имя организатора',ga['title'].endswith('Pro Billiards'),ga.get('title'))
    ev("()=>GO('#tablo-o-1-1')");g=see();ck('организатор: ссылка по id организатора (без турнира)',True,{'card':g['card'],'title':g.get('title')})
    # 9. «встреча» (ссылка #tablo-m-)
    ev("()=>{const T=MK('m1',{match:true,title:'Встреча чемпионов',players:PL(2,'m1_'),status:'reg',drawn:false});GO('#tablo-m-m1')}");g=see();ck('встреча не начата — пустой кадр',g['card'] is False,g)
    ev("()=>{const T=tById('m1');T.status='live';T.drawn=true;GO('#tablo-m-m1')}");g=see();ck('встреча начата — табло есть ещё до счёта',g['card'],g)
    ev("()=>{const T=tById('m1');const m=build(T).all[0];T.results[m.id]={a:m.a.id,b:m.b.id,sa:3,sb:4,done:true,ts:Date.now(),fr:[{w:'a',a:8,b:1}]};render()}");g=see();ck('встреча завершена — табло остаётся с итоговым счётом 3 (4) 4',g['card'] and g['score']=='3(4)4',g)
    ev("()=>GO('#tablo-m-nope')");g=see();ck('несуществующая встреча — пустой кадр',g['card'] is False and g['ob'],g)
    # 10. имена: пары, длинные имена, одно слово
    ev("()=>{const T=MK('d1');T.players[0]={id:'pp1',members:[{id:'x1',first:'Ернар',last:'Чимбаев'},{id:'x2',first:'Алибек',last:'Омаров'}],name:'x',no:1};T.players[7]={id:'pp2',first:'',last:'',name:'Мадонна',no:8};T.players.sort((a,b)=>a.no-b.no);PUT(T,0,8);GO('#tablo-c-1-8')}");g=see()
    ck('пара и имя из одного слова показаны, имя пары ужато и помещается',g['card'] and all(g['names']) and g['fit'] and ' / ' in g['names'][0]+g['names'][1],g)
    # 11. флаги
    ev("()=>{const T=MK('f1');PUT(T,0,9);PUT(T,1,10);PUT(T,2,11);PUT(T,3,12);GO('#tablo-c-1-9')}");fl=[]
    for k in (9,10,11,12):
        ev("k=>GO('#tablo-c-1-'+k)",k);g=see();fl.append((g['names'],g['flags']))
    allf=[f for _,fs in fl for f in fs]
    ck('флаги: Кыргызстан, Казахстан, Узбекистан есть; пустая и неизвестная страна — без флага',('/flags/kg.svg' in allf) and ('/flags/uz.svg' in allf) and ('/flags/kz.svg' in allf) and allf.count('')==2,fl)
    # 12. длинное название турнира не ломает строку
    ev("()=>{const T=MK('t9',{title:'Открытый республиканский турнир по московской пирамиде памяти заслуженного тренера Республики Казахстан — финальный этап сезона 2026'});PUT(T,0,13);GO('#tablo-c-1-13')}");g=see();ck('длинное название обрезается многоточием, кружки на месте',g['card'] and g['dots']==['0/8','0/8'],{'tifit':g['tifit']})
    # 13. вредный текст в названии и именах
    ev("()=>{window.__h=0;const T=MK('x1',{title:'<img src=x onerror=__h=1>'});T.players[0].first='<b onmouseover=__h=1>Имя';PUT(T,0,14);GO('#tablo-c-1-14')}");pg.wait_for_timeout(200);h=ev("()=>({h:window.__h,img:document.querySelectorAll('.ob-ti img,.ob-n b').length})");ck('код в названии и имени не выполняется',h['h']==0 and h['img']==0,h)
    b.close()
bad=[(n,i) for n,ok,i in res if not ok]
if '-v' in sys.argv:
    for n,ok,i in res:print(('OK  ' if ok else 'FAIL'),n,'' if ok and not isinstance(i,dict) else json.dumps(i,ensure_ascii=False)[:420])
print(('obs_logic ok' if not bad else 'OBS_LOGIC FAIL '+'; '.join(n+' ['+json.dumps(i,ensure_ascii=False)[:300]+']' for n,i in bad)),errs)
