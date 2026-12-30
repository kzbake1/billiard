# 30.12.2026: экраны — «Игра до побед» по ходу турнира, убрать игрока, поменять победителя. Ожидается «fix_ui ok» []
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read();bad=[];errs=[]
def ck(n,o):
    if not o:bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for mob in (1,0):
        pg=b.new_context(viewport={'width':393 if mob else 1280,'height':852},is_mobile=bool(mob),has_touch=bool(mob)).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(900);pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(900)
        E=pg.evaluate;W=lambda t=300:pg.wait_for_timeout(t);t='телефон: ' if mob else 'компьютер: ';sh=lambda n:pg.screenshot(path=f'/tmp/fx_{n}_{mob}.png')
        E("""()=>{S.pwOk=true;const T={id:'zz1',clubId:S.session,title:'Проба',discipline:'Московская пирамида',format:'de',playoff:'auto',bv:4,po2:1,raceTo:4,status:'live',drawn:true,date:new Date().toISOString().slice(0,10),players:[...Array(14)].map((_,i)=>({id:'q'+i,first:'Имя'+i,last:'Игрок',name:'Игрок Имя'+i,no:i+1})),applications:[],results:{},groups:{count:2,advance:2},pub:true,createdAt:Date.now()};S.tournaments.unshift(T);save();go('t-zz1');render()}""");W()
        T=lambda x:E("()=>{const T=tById('zz1'),b=build(T);return "+x+"}")
        E("""()=>{const T=tById('zz1');for(let i=0;i<5;i++){const m=build(T).all.find(m=>m.state==='ready');T.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:0,done:true,forced:true,start:Date.now()-6e5,end:Date.now(),ts:Date.now(),table:1}}save();render()}""");W()
        # норма
        E("A.editT()");W();ck(t+'поле есть',pg.locator('#e-race').input_value()=='4' and 'сыгранных не изменится' in pg.inner_text('#modal'));sh('race')
        pg.fill('#e-race','');pg.click('[data-act=saveT]');W();ck(t+'пустое',T('T.raceTo')==4 and 'от 1 до 25' in pg.inner_text('#e-err'))
        pg.fill('#e-race','2');pg.click('[data-act=saveT]');W(500);ck(t+'стало 2',T('T.raceTo')==2 and T("Object.values(T.results).every(r=>!r.forced&&r.sa===2&&r.done)"));ck(t+'в базе 2',E("(__DB.tournament.find(x=>x.id==='zz1')||{data:{}}).data.raceTo")==2)
        # убрать
        idp=T("T.players.find(p=>canRep(T,p.id)&&outTry(T,p.id)&&outTry(T,p.id).op).id");n=T('T.players.length');done=T("b.all.filter(m=>m.state==='done').length")
        E("id=>{UI.tab.zz1='people';render();A.editP({dataset:{id}})}",idp);W();sh('edit');ck(t+'две кнопки',pg.locator('[data-act=repOpen]').is_visible() and pg.locator('[data-act=outAsk]').is_visible())
        pg.click('[data-act=outAsk]');W();sh('out');ck(t+'окно','пройдёт дальше без игры' in pg.inner_text('#modal'));pg.click('[data-act=outOk]');W(500)
        ck(t+'ушёл',T('T.players.length')==n-1 and T("b.all.filter(m=>m.state==='done').length")==done and E("(__DB.tournament.find(x=>x.id==='zz1')).data.players.length")==n-1 and T('T.hole.length')==1)
        # сыгравший — без кнопок
        E("()=>{const T=tById('zz1');A.editP({dataset:{id:Object.values(T.results)[0].a}})}");W();ck(t+'игравшего не убрать',pg.locator('[data-act=outAsk]').count()==0);E('closeModal()')
        # опоздавший на свободное место
        E("()=>{UI.tab.zz1='people';render()}");W();pg.fill('#lt-last','Опоздалов');pg.fill('#lt-first','Ерлан');pg.click('[data-act=lateFind]');W(400);ck(t+'текст опоздавшего','можно заменить или убрать' in pg.inner_text('#modal'));pg.click('[data-act=lateOk]');W(500);ck(t+'опоздавший в сетке',T("T.players.length")==n and T("(()=>{const s=new Set();b.all.forEach(m=>[m.a,m.b].forEach(x=>x.t==='p'&&s.add(x.id)));return T.players.every(p=>s.has(p.id))})()"))
        # победитель
        E("""()=>{const T=tById('zz1');for(let i=0;i<14;i++){const m=build(T).all.find(m=>m.state==='ready');if(!m)break;T.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:1,done:true,start:Date.now(),end:Date.now(),ts:Date.now(),table:1}}UI.tab.zz1='grid';save();render()}""");W()
        q=T("(()=>{const m=b.all.find(m=>m.state==='done'&&mDeps(T,b,m).length===2&&swapTry(T,m.id,m.res.sb,m.res.sa));return {id:m.id,sa:m.res.sa,sb:m.res.sb,w:m.winner.id,l:m.loser.id}})()");d=T("b.all.filter(m=>m.state==='done').length")
        E("id=>{CUR={T:tById('zz1'),b:build(tById('zz1'))};A.match(Object.assign(document.createElement('div'),{}).appendChild((()=>{const d=document.createElement('div');d.dataset.mid=id;return d})()))}",q['id']);W();ck(t+'подсказка','записан наоборот' in pg.inner_text('#modal'));pg.fill('#sa',str(q['sb']));pg.fill('#sb',str(q['sa']));pg.click('[data-act=saveRes]');W();sh('swap');ck(t+'вопрос','Поменять победителя?' in pg.inner_text('#modal') and T(f"b.all.find(m=>m.id==='{q['id']}').winner.id")==q['w'])
        pg.click('[data-act=swOk]');W(500);ck(t+'сменился',T(f"b.all.find(m=>m.id==='{q['id']}').winner.id")==q['l'] and T("b.all.filter(m=>m.state==='done').length")==d)
        # отмена ничего не меняет; обычная правка счёта работает
        E("id=>{CUR={T:tById('zz1'),b:build(tById('zz1'))};A.match(Object.assign(document.createElement('div'),{}).appendChild((()=>{const d=document.createElement('div');d.dataset.mid=id;return d})()))}",q['id']);W();pg.fill('#sa',str(q['sa']));pg.fill('#sb',str(q['sb']));pg.click('[data-act=saveRes]');W();pg.click('#modal .btn.ghost');W();ck(t+'отмена',T(f"b.all.find(m=>m.id==='{q['id']}').winner.id")==q['l'])
        # год в дате идущего турнира
        ck(t+'дата без года',E("()=>{const T=Object.assign({},tById('zz1'),{date:'2026-10-19',status:'live'});const f=almatyToday;return fdate('2026-10-19').includes('2026')&&dDiff('2026-10-19','2027-01-02')<300}"))
    b.close()
print('fix_ui ok' if not bad and not errs else 'FIX FAIL',bad,errs)
