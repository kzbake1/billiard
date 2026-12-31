# 31.12.2026: остановить круговой, который не доиграли: места по таблице, несыгранное пустое, можно открыть снова. Ожидается «halt ok» []
import os,sys,json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read();bad=[];errs=[]
REAL=json.load(open(sys.argv[1])) if len(sys.argv)>1 else None
def ck(n,o):
    if not o:bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for mob in (1,0):
        pg=b.new_context(viewport={'width':393 if mob else 1280,'height':852},is_mobile=bool(mob),has_touch=bool(mob),timezone_id='Asia/Almaty').new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(900);pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(900)
        E=pg.evaluate;W=lambda t=400:pg.wait_for_timeout(t);t='телефон: ' if mob else 'компьютер: ';sh=lambda n:pg.screenshot(path=f'/tmp/ha_{n}_{mob}.png')
        E("""R=>{S.pwOk=true;const T=R||{title:'Лига',discipline:'Московская пирамида',format:'rr',raceTo:2,status:'live',drawn:true,players:[...Array(9)].map((_,i)=>({id:'q'+i,first:'Имя'+i,last:'Игрок',name:'Игрок Имя'+i,no:i+1})),results:{},groups:{count:2,advance:2}};
          Object.assign(T,{id:'zz1',clubId:S.session,pub:true,date:'2026-10-19',dateEnd:'',applications:[]});
          if(!R)for(const [a,b,x,y] of [[0,1,2,0],[0,2,2,1],[1,2,2,0],[3,0,0,2],[4,5,2,0],[6,7,1,2]])T.results['rq'+a+'-q'+b]={a:'q'+a,b:'q'+b,sa:x,sb:y,done:true,start:Date.now()-9e5,end:Date.now(),ts:Date.now(),table:1};
          S.tournaments.unshift(T);UI.tab.zz1='grid';save();go('t-zz1');render()}""",REAL);W()
        T=lambda x:E("()=>{const T=tById('zz1'),b=build(T);return "+x+"}")
        top=T("b.groups[0].standings.map(r=>r.id)");dn=T("b.all.filter(m=>m.state==='done').length");tot=T('b.all.length')
        # идёт встреча — нельзя
        E("()=>{const T=tById('zz1'),m=build(T).all.find(m=>m.state==='ready');T.results[m.id]={a:m.a.id,b:m.b.id,sa:0,sb:0,live:true,start:Date.now(),ts:Date.now(),table:1};window.__k=m.id;render()}");W()
        pg.click('.zdots');W();ck(t+'в меню',pg.locator('[data-act=haltAsk]').is_visible());sh('menu');pg.click('[data-act=haltAsk]');W();ck(t+'с идущей нельзя',pg.locator('[data-act=haltT]').count()==0 and not T('!!T.halt'))
        E("()=>{const T=tById('zz1');delete T.results[window.__k];render()}");W();pg.click('.zdots');W();pg.click('[data-act=haltAsk]');W();x=pg.inner_text('#modal');ck(t+'окно',f'Сыграно {dn} из {tot}' in x and 'побед' in x);sh('ask')
        pg.click('[data-act=haltT]');W(700);sh('res');x=pg.inner_text('#app')
        ck(t+'завершён',T('b.finished')and T("tStatus(T)")=='done' and 'Турнир остановлен' in x and 'Итоговые места' in x and 'Победитель' in x)
        pl=T("b.places.flatMap(q=>q.ids)");nz=T("b.groups[0].standings.filter(r=>r.pl).map(r=>r.id)")
        ck(t+'места по таблице',pl[:len(nz)]==[i for i in top if i in nz] and len(set(pl))==T('T.players.length'));ck(t+'не игравшие вместе',T("b.places.filter(q=>q.label).length")==(1 if len(nz)<T('T.players.length') else 0))
        ck(t+'в базе',E("!!(__DB.tournament.find(x=>x.id==='zz1')||{data:{}}).data.halt"));ck(t+'несыгранные не ждут',T("b.all.filter(m=>['ready','wait','live'].includes(m.state)).length")==0 and T("b.all.filter(m=>m.state==='done').length")==dn)
        for tb in('grid','sheet','people'):
            E("x=>{UI.tab.zz1=x;render()}",tb);W();ck(t+tb+' открылась','undefined' not in pg.inner_text('#app') and (tb!='sheet' or 'ждут' not in pg.inner_text('#app')))
        E("()=>{UI.tab.zz1='grid';UI.rrv='tours';render()}");W();ck(t+'туры','undefined' not in pg.inner_text('#app'));E("UI.rrv='cross'")
        E("go('home');render()");W();x=pg.inner_text('#app');i=x.find('Завершённые');ck(t+'первым в завершённых',i>=0 and 0<=x.find(T('T.title'),i)<i+400 and T('T.title') not in x[:i]);E("scrollTo(0,document.body.scrollHeight/3)");sh('home')
        # зритель и игрок без ошибок
        E("id=>{location.hash='#p-'+id;render()}",top[0]);W();ck(t+'карточка игрока','undefined' not in pg.inner_text('#app'))
        # открыть снова
        E("()=>{UI.tab.zz1='result';go('t-zz1');render()}");W();pg.click('[data-act=reopenT]');W(600);ck(t+'снова идёт',T("tStatus(T)")=='live' and not T('!!T.closed') and T("T.dateEnd")=='' and T("b.all.some(m=>m.state==='ready')"))
        # в других сетках кнопки нет
        ck(t+'в сетке на вылет нет',E("()=>{const T=Object.assign({},tById('zz1'),{format:'de',results:{}});return !canHalt(T,build(T))}"))
    b.close()
print('halt ok' if not bad and not errs else 'HALT FAIL',bad,errs)
