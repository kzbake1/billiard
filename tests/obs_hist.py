# 21.12.2026: табло трансляции — под названием турнира строка «Партии» со счётом по шарам каждой сыгранной партии, цифра победителя выделена. Ожидается «obs_hist ok» и [].
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""(o)=>{save=()=>{};const P=[{id:'a1',first:'Арсен',last:'Калыбек уулу',name:'x',no:1,country:'Кыргызстан'},{id:'b1',first:'Ернар',last:'Чимбаев',name:'x',no:2,country:'Казахстан'},{id:'c1',first:'Игрок',last:'Третий',name:'x',no:3},{id:'d1',first:'Игрок',last:'Четвёртый',name:'x',no:4}];
 const T={id:'ob1',clubId:'c-1',title:'International GABER Cup',discipline:o.cont?'Свободная пирамида с продолжением':'Московская пирамида',format:'se',bv:4,raceTo:o.race||4,status:'live',drawn:true,pub:true,balls:o.balls!==false,date:'2026-12-21',players:P,results:{},applications:[]};
 const m=build(T).all.find(x=>x.state==='ready'&&x.a.t==='p'&&x.b.t==='p');const A=m.a.id==='a1'||m.a.id==='c1';
 const fr=(o.fr||[]).map(f=>f.length?{w:f[0]>f[1]?'a':'b',a:f[0],b:f[1]}:{w:f.w});
 T.results[m.id]={a:m.a.id,b:m.b.id,sa:fr.filter(f=>f.w==='a').length,sb:fr.filter(f=>f.w==='b').length,ba:3,bb:1,fr,live:!o.done,done:!!o.done,table:1,ts:Date.now(),start:Date.now()};
 S.tournaments=S.tournaments.filter(t=>t.id!=='ob1');S.tournaments.push(T);location.hash='#tablo-c-1-1';render()}"""
GEO="""()=>{const h=document.querySelector('.ob-h'),c=document.querySelector('.ob-c'),w=document.querySelector('.ob-w');if(!c)return{nocard:1};const R=e=>{const r=e.getBoundingClientRect();return{l:r.left,r:r.right,t:r.top,b:r.bottom,h:r.height,w:r.width}};
 return {has:!!h,items:h?[...h.querySelectorAll('.ob-g')].map(g=>g.textContent):[],win:h?[...h.querySelectorAll('.ob-g')].map(g=>[...g.querySelectorAll('b')].map(b=>b.classList.contains('w')?1:0).join('')):[],
  lab:h?h.querySelector('em').textContent:'',card:R(c),row:h?R(h):null,m:R(document.querySelector('.ob-m')),fit:h?h.scrollWidth<=h.clientWidth+1:true,inCard:h?R(h).b<=R(c).b+.5&&[...h.children].every(x=>R(x).l>=R(h).l-.5&&R(x).r<=R(h).r+.5):true,
  logo:document.querySelectorAll('.ob img.ob-lg,.ob img[src*=logo]').length,wc:h?[...h.querySelectorAll('b.w')].map(b=>getComputedStyle(b).color)[0]:'',score:document.querySelector('.ob-s').textContent,vh:innerHeight,bottom:R(c).b,names:[...document.querySelectorAll('.ob-n')].map(n=>n.textContent)}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)[:300]+']' if info!='' else ''))
    def run(vw,vh,o,shot=None):
        pg=b.new_context(viewport={'width':vw,'height':vh}).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(800);pg.evaluate(SET,o);pg.wait_for_timeout(500);g=pg.evaluate(GEO)
        if shot:pg.screenshot(path=shot,type='jpeg',quality=75)
        pg.context.close();return g
    for vw,vh in ((1920,1080),(1280,720)):
        t=f'{vw}: '
        g0=run(vw,vh,{'fr':[]});ck(t+'партий ещё нет — строки нет',g0.get('has') is False,g0)
        g=run(vw,vh,{'fr':[[8,4],[6,8],[8,7]]},f'/tmp/ud/obs_{vw}.jpg')
        ck(t+'строка есть, подпись «Партии»',g['has'] and g['lab']=='Партии',g.get('lab'))
        ck(t+'партии по порядку со счётом',g['items']==['8:4','6:8','8:7'],g['items'])
        ck(t+'выделена цифра победителя',g['win']==['10','01','10'] and g['wc']=='rgb(22, 103, 255)',[g['win'],g['wc']])
        ck(t+'счёт встречи 2 (4) 1',g['score'].replace(' ','')=='2(4)1',g['score'])
        ck(t+'строка под названием, внутри карточки',g['row'] and abs(g['row']['t']-g['m']['b'])<1 and g['inCard'] and g['fit'],[g['row'],g['m']])
        ck(t+'карточка выросла вверх, низ на месте',abs(g['bottom']-g0['bottom'])<1 and g['card']['h']>g0['card']['h'],[g['bottom'],g0['bottom']])
        ck(t+'карточка в кадре',g['card']['b']<=vh and g['card']['t']>=0)
        ck(t+'логотипа kazbilliard на табло нет',g['logo']==0 and g0['logo']==0,[g['logo'],g0['logo']])
        gm=run(vw,vh,{'fr':[[8,4],{'w':'b'},[8,7]]});ck(t+'партия без шаров — прочерк на своём месте',gm['items']==['8:4','—','8:7'],gm['items'])
        gn=run(vw,vh,{'fr':[{'w':'a'},{'w':'b'}],'balls':False});ck(t+'шары не считались — строки нет',gn['has'] is False)
        gl=run(vw,vh,{'race':13,'fr':[[8,i%8] if i%2 else [i%8,8] for i in range(20)]});ck(t+'длинная встреча: последние 12 партий, всё помещается',len(gl['items'])==13 and gl['items'][0]=='…' and gl['fit'] and gl['inCard'],[len(gl['items']),gl['fit']])
        g13=run(vw,vh,{'race':7,'fr':[[8,7] if i%2 else [7,8] for i in range(13)]});ck(t+'встреча до 7 побед целиком: 13 партий помещаются',len(g13['items'])==13 and g13['items'][0]!='…' and g13['fit'] and g13['inCard'],[len(g13['items']),g13['fit']])
        gc=run(vw,vh,{'cont':True,'fr':[[8,4]]});ck(t+'пирамида с продолжением — строки нет',gc.get('has') is False)
    # заставка с анимацией логотипа: на табло её нет совсем, на остальном сайте есть
    INIT="window.__ld=0;window.__top=0;new MutationObserver(()=>{if(document.querySelector('.ld'))window.__ld=1;const t=document.querySelector('header.top');if(t&&document.body&&getComputedStyle(t).display!=='none'&&t.getBoundingClientRect().height>0&&!document.querySelector('.ld'))window.__top=1}).observe(document,{childList:true,subtree:true});"
    for hash_,want in (('#tablo-c-1-1',0),('#home',1)):
        pg=b.new_context(viewport={'width':1280,'height':720}).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.add_init_script(INIT)
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html'+hash_);pg.wait_for_timeout(1200)
        r=pg.evaluate("()=>({ld:window.__ld,top:window.__top,obs:document.documentElement.classList.contains('obs'),bg:getComputedStyle(document.body).backgroundColor,card:!!document.querySelector('.ob')})")
        if want==0:ck('табло: заставки нет, шапка сайта не мелькает, фон прозрачный',r['ld']==0 and r['top']==0 and r['obs'] and r['bg'] in('rgba(0, 0, 0, 0)','transparent') and r['card'],r)
        else:ck('главная: заставка осталась',r['ld']==1 and not r['obs'],r)
        pg.context.close()
    print(('obs_hist ok' if not bad else 'OBS_HIST FAIL '+'; '.join(bad)),errs);b.close()
