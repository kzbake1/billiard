# 28.12.2026: выбор полной сетки в «Схеме»: 20 игроков → 32-16, опоздавший 25-й добавляется, выбор запоминается
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read();R={}
def ck(k,v,w=True):R[k]=(v==w) or v
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1300,'height':950});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    w=lambda t=400:pg.wait_for_timeout(t);shot=lambda n:os.environ.get('SHOT') and pg.screenshot(path=f'/tmp/wd_{n}.png')
    pg.goto('http://localhost:8765/index.html#cabinet');w(1200);pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');w(1500)
    pg.evaluate("""()=>{S.pwOk=true;S.tournaments.push({id:'wd1',po2:1,bv:4,title:'Полная сетка',clubId:S.session,city:'Алматы',discipline:'Московская пирамида',date:almatyToday(),status:'reg',pub:true,format:'de',playoff:'auto',raceTo:2,drawn:true,results:{},applications:[],groups:{count:4,advance:2},seedMode:'list',players:Array.from({length:20},(_,i)=>({id:'z'+i,last:'Игрок'+(i+1),first:'Имя',name:'Игрок'+(i+1)+' Имя',no:i+1}))});save();location.hash='#t-wd1';UI.tab.wd1='people';render()}""");w()
    pg.evaluate("A.schOpen()");w(300)
    ops=pg.evaluate("[...document.querySelector('[data-sch=grid]').options].map(o=>o.textContent)");ck('варианты',ops,['24-4','24-8','24-16','32-4','32-8','32-16','Олимпийка 32','Группы + плей-офф','Круговая'])
    ck('по умолчанию как раньше',pg.input_value('[data-sch=grid]').count(':w'),0)
    pg.select_option('[data-sch=grid]','de:16:w');w(300);shot('sch');ck('подсказка',pg.inner_text('.sch-sum').count('12 пустых мест'),1)
    pg.click('[data-act=schApply]');w(700);shot('grid')
    ck('сетка 32-16',pg.evaluate("[CUR.b.name,CUR.T.wide,CUR.b.wb[0].matches.length,CUR.b.wb[0].matches.filter(m=>m.state==='ready').length]"),['32-16',1,16,4])
    ck('записано',pg.evaluate("__DB.tournament.find(t=>t.id==='wd1').data.wide"),1)
    ck('опоздавшие: 12 мест, 24-й и 25-й тоже входят',pg.evaluate("()=>{const T=JSON.parse(JSON.stringify(CUR.T)),o=[];for(let i=0;i<12;i++){const r=lateSpots(T);o.push((r.spots||r.out||r).length||r.why);const L=r.spots||r.out||r;if(!L||!L.length)break;T.players.push(Object.assign({id:'l'+i,last:'Л'+i,first:'И',name:'Л'+i,no:21+i},L[0].extra))}return [o[0],T.players.length,build(T).name]}"),[12,32,'32-16'])
    pg.evaluate("A.schOpen()");w(300);ck('выбор запомнен',pg.input_value('[data-sch=grid]'),'de:16:w')
    pg.select_option('[data-sch=grid]','de:16');w(200);pg.click('[data-act=schApply]');w(500);ck('вернули 24-16',pg.evaluate("[CUR.b.name,'wide' in CUR.T]"),['24-16',False])
    ck('ошибки',errs+([pg.evaluate("window.__zErr")] if pg.evaluate("window.__zErr") else []),[])
bad={k:v for k,v in R.items() if v is not True};print('wide_ui ok' if not bad else bad)
