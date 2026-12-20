# Сообщение об ошибке в окне видно на телефоне: при отказе сменить имя сыгравшему игроку надпись не остаётся под кнопками. Ожидается «err_visible ok» и [].
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""()=>{S.session='c-1';window.__saved=0;save=()=>{window.__saved++};const c=club('c-1');c.roster=c.roster||[];
  const P=Array.from({length:24},(_,i)=>({id:'e'+i,first:i===14?'Едуард':'Игрок',last:i===14?'Пак':'Фамилия'+'абвгдежзиклмнопрстуфхцчшэюя'[i],name:'x',no:i+1,seed:false,sex:'М',city:'Алматы',rank:'б/р',country:'Казахстан'}));P.forEach(p=>c.roster.push(Object.assign({},p)));
  S.tournaments=S.tournaments.filter(t=>t.id!=='old'&&t.id!=='ep1');
  S.tournaments.push({id:'old',clubId:'c-1',title:'Старый',format:'se',status:'live',closed:true,pub:true,date:'2026-12-01',players:[P[14],P[0]].map(x=>Object.assign({},x)),results:{'r1-0':{a:'e14',b:'e0',sa:2,sb:0,done:true}}});
  S.tournaments.push({id:'ep1',clubId:'c-1',title:'Воскресенье',format:'de',playoff:8,bv:4,raceTo:2,status:'live',drawn:true,pub:true,date:'2026-12-20',players:P,results:{},applications:[]});
  location.hash='#t-ep1';UI.tab['ep1']='people';render()}"""
VIS="""(id)=>{const e=document.getElementById(id);if(!e)return {no:1};const r=e.getBoundingClientRect();const h=document.elementFromPoint(r.left+20,r.top+r.height/2);return {text:e.textContent.trim().slice(0,40),top:Math.round(r.top),bottom:Math.round(r.bottom),vh:innerHeight,vis:r.height>0&&r.top>=0&&r.bottom<=innerHeight&&(h===e||e.contains(h))}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)+']' if info!='' else ''))
    for vw,vh,mob in ((393,760,True),(360,640,True),(1280,700,False)):
        t=f'{vw}x{vh}: ';pg=b.new_context(viewport={'width':vw,'height':vh},is_mobile=mob,has_touch=mob).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(900);pg.evaluate(SET);pg.wait_for_timeout(300)
        # имя сыгравшего игрока: отказ виден
        pg.evaluate("()=>A.editP({dataset:{id:'e14'}})");pg.wait_for_timeout(300)
        ck(t+'пока ошибки нет, окно не прокручено',pg.evaluate("()=>document.querySelector('#modal .dlg').scrollTop===0&&!document.getElementById('ep-err').textContent"))
        pg.fill('#ep-first','Эдуард');pg.evaluate("()=>document.querySelector('#modal [data-act=saveP]').click()");pg.wait_for_timeout(900);r=pg.evaluate(VIS,'ep-err')
        ck(t+'отказ сменить имя виден на экране',r.get('vis') and 'другой клуб' in r.get('text',''),r)
        ck(t+'имя не изменилось, ничего не сохранено',pg.evaluate("()=>S.tournaments.find(t=>t.id==='ep1').players[14].first==='Едуард'&&window.__saved===0"))
        # ошибка в годе рождения у новичка тоже видна
        pg.evaluate("()=>{closeModal();A.editP({dataset:{id:'e3'}})}");pg.wait_for_timeout(300)
        pg.fill('#ep-birth','1800');pg.evaluate("()=>document.querySelector('#modal [data-act=saveP]').click()");pg.wait_for_timeout(900);r=pg.evaluate(VIS,'ep-err')
        ck(t+'ошибка года рождения видна',r.get('vis') and 'год' in r.get('text',''),r)
        # без ошибки сохраняется и окно закрывается
        pg.fill('#ep-birth','1990');pg.fill('#ep-first','Новое');pg.evaluate("()=>document.querySelector('#modal [data-act=saveP]').click()");pg.wait_for_timeout(400)
        ck(t+'новичок сохраняется',pg.evaluate("()=>S.tournaments.find(t=>t.id==='ep1').players[3].first==='Новое'&&window.__saved>=1&&!document.getElementById('modal').classList.contains('open')"))
        pg.context.close()
    print(('err_visible ok' if not bad else 'ERR_VISIBLE FAIL '+'; '.join(bad)),errs);b.close()
