# 21.12.2026: кабинет клуба с идущим или ближайшим турниром — у списка «Турниры клуба» видны названия, заголовки колонок не наезжают друг на друга. Ожидается «cab_now ok» и [].
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""(mode)=>{S.session='c-1';save=()=>{};const P=n=>Array.from({length:n},(_,i)=>({id:'q'+i,first:'Игрок',last:'Номер'+String.fromCharCode(1040+i),name:'x',no:i+1}));
 const mk=(id,title,date,fin,st)=>{const T={id,clubId:'c-1',title,format:'se',bv:2,raceTo:2,status:st||'live',drawn:st!=='reg',pub:true,date,players:P(4),results:{},applications:[]};
   if(fin){for(let k=0;k<9;k++){const m=build(T).all.find(x=>x.state==='ready');if(!m)break;T.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:0,done:true,ts:Date.now()}}}return T};
 S.tournaments=[mk('d1','Кубок выходного дня','2026-12-20',1),mk('d2','Турнир памяти чемпиона клуба','2026-12-19',1)];
 if(mode==='live'||mode==='live2')S.tournaments.push(mk('l1','Абсолютка с очень длинным названием турнира для проверки','2026-12-21',0));
 if(mode==='live2')S.tournaments.push(mk('l2','Вторая идущая','2026-12-21',0));
 if(mode==='soon')S.tournaments.push(mk('s1','Ближайший','2099-01-01',0,'reg'));
 location.hash='#cabinet';render()}"""
GEO="""()=>{const R=e=>{const r=e.getBoundingClientRect();return {l:r.left,r:r.right,t:r.top,b:r.bottom,w:r.width}};const hd=document.querySelector('.z-lh.cb-r');if(!hd)return null;
 const h=[...hd.children].map(e=>{const g=document.createRange();g.selectNodeContents(e);return R(g)}).filter(x=>x.w>0);
 const rows=[...document.querySelectorAll('.z-lr.cb-r')].filter(e=>!e.classList.contains('z-lh'));
 const now=document.querySelector('.cb-w .ch-now'),card=hd.parentElement,btn=now&&now.querySelector('.cn-a .btn');
 return {h,overlap:h.some((a,i)=>h.some((b,j)=>j>i&&a.l<b.r-1&&b.l<a.r-1)),tw:rows.map(e=>Math.round(e.querySelector('.t').getBoundingClientRect().width)),tt:rows.map(e=>e.querySelector('.t').textContent.trim().slice(0,12)),
  card:R(card),now:now&&R(now),nowAbove:now?R(now).b<=R(card).t:null,btnIn:btn?R(btn).r<=R(now).r+.5&&R(btn).l>=R(now).l:null,nNow:document.querySelectorAll('.cb-w .ch-now').length,over:document.documentElement.scrollWidth>innerWidth+1,
  inside:now?[...now.children].every(c=>{const x=R(c);return x.w===0||(x.l>=R(now).l-.5&&x.r<=R(now).r+.5)}):true}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)[:260]+']' if info!='' else ''))
    for vw,mob in ((1440,False),(1191,False),(1000,False),(900,False),(800,False),(390,True)):
        for mode in ('none','live','live2','soon'):
            t=f'{vw} {mode}: ';pg=b.new_context(viewport={'width':vw,'height':800},is_mobile=mob,has_touch=mob).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
            pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(800);pg.evaluate(SET,mode);pg.wait_for_timeout(450);g=pg.evaluate(GEO)
            ck(t+'список есть',g is not None)
            if g:
                ck(t+'названия турниров видны',len(g['tw'])>=2 and all(w>=120 for w in g['tw']),g['tw'])
                if vw>760:ck(t+'заголовки колонок не наезжают',not g['overlap'],[(round(x['l']),round(x['r'])) for x in g['h']])
                ck(t+'страница не шире экрана',not g['over'])
                if mode!='none' and vw>760:  # на телефоне блока «Сейчас» в кабинете нет — так было и раньше
                    ck(t+'блок «Сейчас» есть и стоит над списком',g['nNow']==(2 if mode=='live2' else 1) and g['nowAbove'],[g['nNow'],g['nowAbove']])
                    ck(t+'содержимое блока не вылезает',g['inside'] and g['btnIn'])
                    if vw>760:ck(t+'список во всю ширину',g['card']['w']>vw*0.7,g['card']['w'])
            if mode in('live','soon') and vw in(1191,900,390):pg.screenshot(path=f'/tmp/ud/cab_{mode}_{vw}.jpg',type='jpeg',quality=70)
            pg.context.close()
    print(('cab_now ok' if not bad else 'CAB_NOW FAIL '+'; '.join(bad)),errs);b.close()
