# «Отменить жеребьёвку»: пока сетка не построена, клуб сбрасывает номера участников; участники остаются. Ожидается «undraw ok» и [].
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""()=>{S.session='c-1';window.__saved=0;save=()=>{window.__saved++};
  const P=[1,2,4,5,7].map((no,i)=>({id:'u'+i,first:'Игрок',last:'Номер'+(i+1),name:'Номер'+(i+1)+' Игрок',no,seed:false}));
  S.tournaments=S.tournaments.filter(t=>t.id!=='ud1');
  S.tournaments.push({id:'ud1',clubId:'c-1',title:'Отмена жеребьёвки',format:'de',playoff:4,third:false,raceTo:2,status:'reg',drawn:true,seeds:0,pub:true,date:'2026-12-20',players:P,results:{},applications:[]});
  location.hash='#t-ud1';UI.tab['ud1']='people';UI.tmenu=null;render()}"""
T="()=>{const T=S.tournaments.find(t=>t.id==='ud1');return {st:T.status,n:T.players.length,ids:T.players.map(p=>p.id).join(','),nos:T.players.map(p=>p.no===undefined?'-':p.no).join(','),drawn:!!T.drawn,saved:window.__saved}}"
PAGE="()=>{const a=document.getElementById('app');const sch=a.querySelector('[data-act=schOpen]');return {txt:a.innerText,sch:!!sch&&sch.disabled,th:(a.querySelector('.pl-p thead th')||{}).textContent,pos:[...a.querySelectorAll('.pl-p tbody td.pos')].map(x=>x.textContent.trim()).join(','),over:document.documentElement.scrollWidth>innerWidth+1}}"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)+']' if info!='' else ''))
    for vw,vh,mob in ((1280,900,False),(390,844,True)):
        t=f'{vw}: ';pg=b.new_context(viewport={'width':vw,'height':vh},is_mobile=mob,has_touch=mob).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(900)
        # 1. через меню турнира
        pg.evaluate(SET);pg.wait_for_timeout(300)
        pg.click('[data-act=tmenu]');pg.wait_for_timeout(250)
        ck(t+'в меню есть «Отменить жеребьёвку»',pg.evaluate("()=>{const e=document.querySelector('[data-act=askUndraw]');if(!e)return false;const r=e.getBoundingClientRect();return /Отменить жеребьёвку/.test(e.textContent)&&r.width>0&&r.left>=0&&r.right<=innerWidth}"))
        ck(t+'пункта «Отменить сетку» в подготовке нет',pg.evaluate("()=>!document.querySelector('[data-act=askUnbuild]')"))
        pg.click('[data-act=askUndraw]');pg.wait_for_timeout(250)
        ck(t+'сайт переспрашивает',pg.evaluate("()=>/Отменить жеребьёвку\\?/.test(document.getElementById('modal').textContent)"))
        ck(t+'до подтверждения ничего не меняется',pg.evaluate(T)['drawn'] is True and pg.evaluate(T)['saved']==0,pg.evaluate(T))
        pg.click('#modal .btn.ghost[data-act=close]');pg.wait_for_timeout(200)
        ck(t+'«Нет» ничего не меняет',pg.evaluate(T)['nos']=='1,2,4,5,7' and pg.evaluate(T)['saved']==0,pg.evaluate(T))
        pg.click('[data-act=tmenu]');pg.wait_for_timeout(200);pg.click('[data-act=askUndraw]');pg.wait_for_timeout(200)
        pg.click('[data-act=undrawT]');pg.wait_for_timeout(350);r=pg.evaluate(T);v=pg.evaluate(PAGE)
        ck(t+'жеребьёвка снята, номера сброшены',r['drawn'] is False and r['nos']=='-,-,-,-,-' and r['st']=='reg',r)
        ck(t+'участники на месте, в том же порядке',r['n']==5 and r['ids']=='u0,u1,u2,u3,u4',r)
        ck(t+'изменение сохранено',r['saved']>=1,r)
        ck(t+'подготовка: «Сначала жеребьёвка», схема закрыта',('Сначала жеребьёвка' in v['txt']) and ('Жеребьёвка проведена' not in v['txt']) and v['sch'] is True,v['txt'][:200])
        ck(t+'в списке порядковые номера 1–5',v['pos']=='1,2,3,4,5',v['pos'])
        ck(t+'страница не шире экрана',not v['over'])
        ck(t+'пункта в меню больше нет',not pg.evaluate("()=>{UI.tmenu='ud1';render();const r=!!document.querySelector('[data-act=askUndraw]');UI.tmenu=null;render();return r}"))
        # жеребьёвку можно провести заново
        pg.click('[data-act=drawOpen]');pg.wait_for_timeout(250)
        ck(t+'без жеребьёвки ссылки «Отменить» в окне нет',pg.evaluate("()=>!document.querySelector('#modal [data-act=askUndraw]')&&!!document.querySelector('#modal [data-act=drawApply]')"))
        pg.click('#modal [data-act=drawApply]');pg.wait_for_timeout(300);r=pg.evaluate(T)
        ck(t+'жеребьёвка заново раздаёт номера 1–5 без пропусков',r['drawn'] is True and r['nos']=='1,2,3,4,5',r)
        # 2. через окно «Жеребьёвка заново»
        pg.click('[data-act=drawOpen]');pg.wait_for_timeout(250)
        ck(t+'в окне жеребьёвки есть «Отменить жеребьёвку»',pg.evaluate("()=>{const e=document.querySelector('#modal [data-act=askUndraw]');if(!e)return false;const r=e.getBoundingClientRect();return r.width>0&&r.height>=36&&r.left>=0&&r.right<=innerWidth}"))
        pg.click('#modal [data-act=askUndraw]');pg.wait_for_timeout(250)
        ck(t+'из окна тоже переспрашивает',pg.evaluate("()=>/Отменить жеребьёвку\\?/.test(document.getElementById('modal').textContent)") and pg.evaluate(T)['drawn'] is True)
        pg.click('[data-act=undrawT]');pg.wait_for_timeout(300);r=pg.evaluate(T)
        ck(t+'из окна жеребьёвка снимается',r['drawn'] is False and r['nos']=='-,-,-,-,-',r)
        ck(t+'окно закрыто',pg.evaluate("()=>{const m=document.getElementById('modal');return !m||!m.textContent.trim()||!m.offsetParent&&getComputedStyle(m.parentElement||m).display==='none'||!document.querySelector('#modal [data-act=undrawT]')}"))
        # 3. когда нельзя
        pg.evaluate("()=>{const T=S.tournaments.find(t=>t.id==='ud1');T.players.forEach((p,i)=>p.no=i+1);T.drawn=true;T.status='live';UI.tmenu='ud1';render()}");pg.wait_for_timeout(200)
        ck(t+'сетка построена — пункта нет, есть «Отменить сетку»',pg.evaluate("()=>!document.querySelector('[data-act=askUndraw]')&&!!document.querySelector('[data-act=askUnbuild]')"))
        pg.evaluate("()=>{A.undrawT({dataset:{id:'ud1'}})}");pg.wait_for_timeout(200)
        ck(t+'прямой вызов при построенной сетке ничего не меняет',pg.evaluate(T)['drawn'] is True and pg.evaluate(T)['nos']=='1,2,3,4,5',pg.evaluate(T))
        pg.evaluate("()=>{const T=S.tournaments.find(t=>t.id==='ud1');T.status='reg';S.session=null;UI.tmenu='ud1';render()}");pg.wait_for_timeout(200)
        ck(t+'гость пункта не видит',pg.evaluate("()=>!document.querySelector('[data-act=askUndraw]')"))
        pg.evaluate("()=>{A.undrawT({dataset:{id:'ud1'}});A.askUndraw({dataset:{id:'ud1'}})}");pg.wait_for_timeout(200)
        ck(t+'гость не может отменить',pg.evaluate(T)['drawn'] is True and not pg.evaluate("()=>!!document.querySelector('#modal [data-act=undrawT]')"))
        ck(t+'без жеребьёвки, встреча, дочерний, идущий — нельзя',pg.evaluate("()=>{const T=S.tournaments.find(t=>t.id==='ud1');const f=x=>canUndraw(Object.assign({},T,x));return canUndraw(T)&&!f({drawn:false})&&!f({match:true})&&!f({parent:'x'})&&!f({status:'live'})&&!f({status:'done'})}"))
        pg.context.close()
    print(('undraw ok' if not bad else 'UNDRAW FAIL '+'; '.join(bad)),errs);b.close()
