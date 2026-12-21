# 21.12.2026: табло трансляции — раз в минуту в синем блоке вместо счёта собирается логотип kazbilliard и уходит. Ожидается «obs_anim ok» и [].
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""()=>{save=()=>{};const P=[{id:'a1',first:'Арсен',last:'Калыбек уулу',name:'x',no:1,country:'Кыргызстан'},{id:'b1',first:'Ернар',last:'Чимбаев',name:'x',no:2,country:'Казахстан'}];
 const T={id:'an1',clubId:'c-1',title:'International GABER Cup',discipline:'Московская пирамида',format:'se',bv:4,raceTo:4,status:'live',drawn:true,pub:true,balls:true,date:'2026-12-21',players:P,results:{},applications:[]};
 const m=build(T).all[0];T.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:1,ba:3,bb:1,fr:[{w:'a',a:8,b:4},{w:'b',a:6,b:8},{w:'a',a:8,b:7}],live:true,done:false,table:1,ts:Date.now(),start:Date.now()};
 S.tournaments=S.tournaments.filter(t=>t.id!=='an1');S.tournaments.push(T);location.hash='#tablo-c-1-1';render()}"""
ST="""()=>{const s=document.querySelector('.ob-s');if(!s)return null;const o=q=>{const e=s.querySelector(q);return e?+getComputedStyle(e).opacity:null};const R=e=>{const r=e.getBoundingClientRect();return[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]};
 const lg=s.querySelector('.ob-lgo svg'),wd=s.querySelector('.ob-wd'),bl=R(s);const lr=lg.getBoundingClientRect(),wr=wd.getBoundingClientRect();
 return {an:s.classList.contains('an'),sc:o('.ob-sc'),lg:o('.ob-lgo'),wd:o('.ob-wd'),circ:o('.ob-lc'),card:R(document.querySelector('.ob-c')),blk:bl,inside:lr.left>=bl[0]-1&&wr.right<=bl[0]+bl[2]+1&&lr.top>=bl[1]-1&&lr.bottom<=bl[1]+bl[3]+1,
  score:s.querySelector('.ob-sc').textContent.replace(/\\s/g,''),names:[...document.querySelectorAll('.ob-n')].map(n=>n.textContent),hist:document.querySelectorAll('.ob-h .ob-g').length,fills:[...s.querySelectorAll('.ob-lgo [fill]')].map(e=>e.getAttribute('fill')).join(','),stroke:s.querySelector('.ob-lk').getAttribute('stroke')}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)[:320]+']' if info!='' else ''))
    for vw,vh in ((1920,1080),(1280,720)):
        t=f'{vw}: ';pg=b.new_context(viewport={'width':vw,'height':vh}).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(800);pg.evaluate(SET);pg.wait_for_timeout(400)
        g0=pg.evaluate(ST);ck(t+'в покое: счёт виден, логотип скрыт, анимации нет',g0 and not g0['an'] and g0['sc']==1 and g0['lg']==0 and g0['score']=='2(4)1',g0)
        ck(t+'логотип белый на синем: белый круг и надпись, синяя буква',g0['fills'].startswith('#FFFFFF') and g0['fills'].endswith('#FFFFFF') and g0['stroke']=='#1667FF',[g0['fills'],g0['stroke']])
        ck(t+'интервал — раз в минуту, длительность около 4 с',pg.evaluate("()=>OB_EVERY===60000&&OB_AD>3500&&OB_AD<5000"))
        pg.evaluate("()=>obsAnim()");pg.wait_for_timeout(2700);g=pg.evaluate(ST)
        ck(t+'середина анимации: счёт скрыт, логотип с надписью собран',g['an'] and g['sc']<0.05 and g['lg']>0.95 and g['wd']>0.95 and g['circ']>0.95,g)
        ck(t+'логотип целиком внутри синего блока',g['inside'],[g['blk']])
        ck(t+'остальное табло не сдвинулось: карточка, имена, строка партий',g['card']==g0['card'] and g['blk']==g0['blk'] and g['names']==g0['names'] and g['hist']==g0['hist']==3,[g['card'],g0['card']])
        pg.screenshot(path=f'/tmp/ud/obs_anim_{vw}.jpg',type='jpeg',quality=75,clip={'x':0,'y':vh*0.66,'width':vw,'height':vh*0.34})
        # перерисовка посреди анимации (пришёл новый счёт) не сбрасывает её
        pg.evaluate("()=>{const T=tById('an1');Object.values(T.results)[0].ba=4;render()}");pg.wait_for_timeout(60);g2=pg.evaluate(ST)
        ck(t+'перерисовка посреди анимации: логотип остался на месте, не начался заново',g2['an'] and g2['lg']>0.95 and g2['wd']>0.9 and g2['sc']<0.05,g2)
        pg.wait_for_timeout(2000);g3=pg.evaluate(ST);ck(t+'конец: счёт вернулся, логотип скрыт, класс анимации снят',(not g3['an']) and g3['sc']==1 and g3['lg']==0 and g3['score']=='2(4)1',g3)
        pg.evaluate("()=>{const T=tById('an1');Object.values(T.results)[0].ba=5;render()}");pg.wait_for_timeout(80);g4=pg.evaluate(ST);ck(t+'перерисовка после анимации: без анимации',(not g4['an']) and g4['sc']==1 and g4['lg']==0,g4)
        # пустой кадр и обычные страницы
        r=pg.evaluate("()=>{location.hash='#tablo-c-1-9';render();obsAnim();return{ob:!!document.querySelector('.ob'),s:!!document.querySelector('.ob-s')}}");ck(t+'пустой стол: анимации нет, ошибок нет',r['ob'] and not r['s'],r)
        r=pg.evaluate("()=>{location.hash='#home';render();const a=OB_AN;obsAnim();return OB_AN===a}");ck(t+'на обычной странице ничего не запускается',r)
        pg.context.close()
    # раз в минуту сама: часы страницы переводим вперёд
    try:
        pg=b.new_context(viewport={'width':1280,'height':720}).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.clock.install()
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html');pg.clock.run_for(900);pg.evaluate(SET);pg.clock.run_for(400)
        pg.clock.run_for(50000);a=pg.evaluate("()=>document.querySelector('.ob-s').classList.contains('an')")
        pg.clock.run_for(11000);b1=pg.evaluate("()=>document.querySelector('.ob-s').classList.contains('an')")
        pg.clock.run_for(6000);c=pg.evaluate("()=>document.querySelector('.ob-s').classList.contains('an')")
        pg.clock.run_for(55000);d=pg.evaluate("()=>document.querySelector('.ob-s').classList.contains('an')")
        ck('сама по часам: на 50-й секунде нет, после 60-й идёт, через 6 с закончилась, через минуту снова идёт',(a,b1,c,d)==(False,True,False,True),(a,b1,c,d));pg.context.close()
    except Exception as e:
        ck('проверка по часам страницы не выполнилась',False,str(e)[:200])
    print(('obs_anim ok' if not bad else 'OBS_ANIM FAIL '+'; '.join(bad)),errs);b.close()
