# 26.12.2026: больше 200 турниров грузятся пачками и не теряются; зритель не качает открытый турнир заново без изменений. Ожидается «many_t ok» []
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read();bad=[];errs=[]
def ck(n,o,i=''):
    if not o:bad.append(n+' '+str(i)[:200])
SEED=""";(()=>{const D=__DB.tournament;D.length=0;for(let i=0;i<450;i++){const id='mt'+String(i).padStart(4,'0');const P=[{id:'pa'+i,first:'И',last:'А'+i,name:'А'+i+' И',no:1},{id:'pz',first:'Общий',last:'Игрок',name:'Игрок Общий',no:2}];
 D.push({id,club_id:i%50===0?'c-1':'c-x',deleted_at:null,rating:false,created_at:new Date(Date.UTC(2026,0,1)+i*36e5).toISOString(),data:{title:'Т'+i,format:'se',status:'live',drawn:true,raceTo:2,bv:4,po2:1,players:P,results:{'w1-1':{a:'pa'+i,b:'pz',sa:0,sb:2,done:true,ts:1}},pub:true,date:'2026-01-02',discipline:'Московская пирамида',_r:3}})}})();"""
FULL="()=>(window.__q||[]).filter(x=>x[0]==='tournament'&&x[1]==='select'&&/(^|,)data(,|$)/.test(x[2])).length"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def page(user='',pre='',h='home',wait=1500):
        pg=b.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));m=mock.replace('let user=null','let user='+user) if user else mock
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=m+SEED+pre,content_type='application/javascript'));pg.goto('http://localhost:8765/index.html#'+h);pg.wait_for_timeout(wait);return pg
    # гость: пришли все, каждый один раз, порядок — новые первыми; статистика полная
    pg=page();r=pg.evaluate("()=>[S.tournaments.length,new Set(S.tournaments.map(t=>t.id)).size,S.tournaments[0].title,S.tournaments[449]&&S.tournaments[449].title,Object.keys(SNAP.t).length,(pStats()['pz']||{}).t||Object.keys(pStats()['pz']||{}),T_CUR]")
    ck('гость: все 450',r[:5]==[450,450,'Т449','Т0',450] and r[6]=='',r)
    ck('старый турнир открывается',pg.evaluate("()=>{location.hash='#t-mt0003';render();return document.getElementById('app').innerText.includes('Т3')}"))
    # зритель на завершённом турнире: без изменений не качает
    pg.wait_for_timeout(200);n0=pg.evaluate(FULL);pg.evaluate("async()=>{for(let i=0;i<4;i++){RS_AT=0;await resyncT()}}");ck('без изменений турнир не качается',pg.evaluate(FULL)==n0,[n0,pg.evaluate(FULL)])
    pg.evaluate("async()=>{const r=__DB.tournament.find(t=>t.id==='mt0003');r.data.title='НОВОЕ';r.data._r=4;RS_AT=0;await resyncT();RS_AT=0;await resyncT()}");pg.wait_for_timeout(200)
    ck('изменение пришло, один раз',pg.evaluate(FULL)==n0+1 and 'НОВОЕ' in pg.inner_text('#app'),[n0,pg.evaluate(FULL)])
    pg.evaluate("async()=>{__DB.tournament.find(t=>t.id==='mt0003').rating=true;RS_AT=0;await resyncT()}");ck('метка рейтинга',pg.evaluate("RATED.has('mt0003')") and pg.evaluate(FULL)==n0+1);pg.close()
    # вторая пачка сначала не пришла (связь) — повтор
    pg=page(pre=";window.__nf=0;window.__netfail=st=>st.t==='tournament'&&st.f.length>1&&st.op==='select'&&st.lim===200&&window.__nf++<1;",wait=5500);r=pg.evaluate("[S.tournaments.length,__nf]");ck('обрыв: догрузил после повтора',r[0]==450 and r[1]>=2,r);pg.close()
    # клуб: свои турниры (в том числе самый старый) есть сразу, удалённый не возвращается, чужие не трогаем
    pg=page(user="{id:'u-club',email:'club@x.kz'}",pre=";const _nf=[];window.__hold=1;window.__netfail=st=>window.__hold&&st.t==='tournament'&&st.lim===200&&st.f.length>1;",wait=1500)
    r=pg.evaluate("()=>[S.session,S.tournaments.length,S.tournaments.filter(t=>t.clubId==='c-1').length,Object.keys(SNAP.own).length]");ck('клуб: свои 9 сразу, до остальных',r[0]=='c-1' and r[2]==9 and r[3]==9 and r[1]<450,r)
    pg.evaluate("()=>{S.tournaments=S.tournaments.filter(t=>t.id!=='mt0000');save();window.__hold=0}");pg.wait_for_timeout(5000)
    r=pg.evaluate("()=>[S.tournaments.length,S.tournaments.some(t=>t.id==='mt0000'),__DB.tournament.filter(t=>t.deleted_at).map(t=>t.id)]");ck('удалённый не вернулся, удалён только он',r==[449,False,['mt0000']],r)
    r=pg.evaluate("async()=>{const T=S.tournaments.find(t=>t.id==='mt0050');T.title='ПРАВКА';save();await new Promise(r=>setTimeout(r,600));return [__DB.tournament.find(t=>t.id==='mt0050').data.title,__DB.tournament.filter(t=>t.deleted_at).length]}");ck('правка старого своего турнира сохраняется',r==['ПРАВКА',1],r);pg.close()
    # вход уже после открытия страницы: закрытый черновик клуба появляется
    pg=page();r=pg.evaluate("async()=>{__DB.tournament.push({id:'mtdraft',club_id:'c-1',deleted_at:null,rating:false,created_at:'2026-12-01T00:00:00Z',data:{title:'Черновик',format:'se',status:'reg',players:[],results:{},pub:false,date:'2026-12-26',_r:1}});await sb.auth.signInWithPassword({email:'club@x.kz',password:'12345678'});await loadSession();return [!!S.tournaments.find(t=>t.id==='mtdraft'),SNAP.own.mtdraft]}");ck('черновик после входа',r==[True,1],r);pg.close();b.close()
print('many_t ok' if not bad else 'MANY_T FAIL '+'; '.join(bad),errs)
