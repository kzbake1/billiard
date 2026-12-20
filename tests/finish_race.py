# 20.12.2026: «закрыл встречу, а она откатилась». Если «Завершить встречу» (или «+») нажимали, пока шла запись предыдущей правки (1–3 с на слабой связи),
# сайт считал новое изменение уже записанным и не отправлял его: на сервере встреча оставалась «играют». Проверяем на медленной «сети» с отдельной копией данных на «сервере».
# Ожидается «finish_race ok» и [].
import os,json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
PREP="""async()=>{const me=S.session;const P=Array.from({length:8},(_,i)=>({id:'r'+i,first:'Игрок',last:'Фам'+'абвгдежз'[i],name:'x',no:i+1,seed:false}));
  const T={id:'rf'+Math.random().toString(36).slice(2,7),clubId:me,title:'Откат',format:'de',playoff:4,bv:4,raceTo:2,status:'live',drawn:true,pub:true,date:'2026-12-20',players:P,results:{},applications:[]};
  S.tournaments.push(T);save();await new Promise(r=>setTimeout(r,700));location.hash='#t-'+T.id;UI.tab[T.id]='grid';render();
  const b=build(T);const m=b.all.find(x=>x.state==='ready');T.results[m.id]={a:m.a.id,b:m.b.id,sa:0,sb:0,live:true,done:false,table:10,ts:Date.now()-3600000,start:Date.now()-3600000};save();await new Promise(r=>setTimeout(r,700));render();
  return {tid:T.id,mid:m.id,inDb:!!window.__DB.tournament.find(x=>x.id===T.id)}}"""
SLOW="""()=>{const of=sb.from.bind(sb);window.__lat=20;window.__echo='none';window.__wr=[];const cp=x=>JSON.parse(JSON.stringify(x));
  sb.from=t=>{const a=of(t);if(t!=='tournament')return a;let isUpd=false;const ou=a.update.bind(a);a.update=(v)=>{isUpd=true;return ou(cp(v))};const oi=a.insert.bind(a);a.insert=(v)=>oi(cp(v));const ot=a.then.bind(a);
    a.then=(res,rej)=>{const lat=window.__lat;if(!isUpd)return new Promise(r=>setTimeout(r,lat*.3)).then(()=>ot(res,rej));
      return new Promise(r=>setTimeout(r,lat*.5)).then(()=>ot(x=>x)).then(out=>{const o=window.__o||{};const row=window.__DB.tournament.find(x=>x.id===o.tid);const snap=row?cp(row):null;if(snap&&o.mid)window.__wr.push({at:Date.now(),done:!!(snap.data.results[o.mid]||{}).done,sc:(snap.data.results[o.mid]||{}).sa+':'+(snap.data.results[o.mid]||{}).sb,r:snap.data._r});
        const echo=()=>{try{if(snap)onRemote({new:snap})}catch(e){window.__eerr=String(e)}};
        if(window.__echo==='early'){echo();return new Promise(r=>setTimeout(r,lat*.5)).then(()=>res(out))}
        if(window.__echo==='late'){return new Promise(r=>setTimeout(r,lat*.5)).then(()=>{setTimeout(echo,150);return res(out)})}
        return new Promise(r=>setTimeout(r,lat*.5)).then(()=>res(out))})};return a}}"""
RUN="""async(o)=>{window.__o=o;window.__lat=o.lat;window.__echo=o.echo;window.__wr=[];const T=S.tournaments.find(t=>t.id===o.tid);CUR.T=T;CUR.b=build(T);const t0=Date.now();
  A.sc({dataset:{mid:o.mid,side:'a',d:'1'}});await new Promise(r=>setTimeout(r,250));CUR.b=build(T);A.sc({dataset:{mid:o.mid,side:'a',d:'1'}});
  await new Promise(r=>setTimeout(r,o.gap));CUR.T=T;CUR.b=build(T);const before=JSON.stringify({done:T.results[o.mid].done,sa:T.results[o.mid].sa});A.finishM({dataset:{mid:o.mid}});const right=!!T.results[o.mid].done;
  const tl=[];for(let i=0;i<40;i++){await new Promise(r=>setTimeout(r,250));tl.push(T.results[o.mid]&&T.results[o.mid].done?1:0)}
  const row=window.__DB.tournament.find(x=>x.id===o.tid);return {before,right,localDone:!!T.results[o.mid].done,dbDone:!!(row.data.results[o.mid]||{}).done,timeline:tl.join(''),writes:window.__wr.map(w=>(w.at-t0)+'ms '+w.sc+(w.done?' done':' live')+' r'+w.r).join(' | '),eerr:window.__eerr||''}}"""
RUN2="""async(o)=>{window.__o=o;window.__lat=o.lat;window.__echo=o.echo;window.__wr=[];const T=S.tournaments.find(t=>t.id===o.tid);CUR.T=T;CUR.b=build(T);
  A.sc({dataset:{mid:o.mid,side:'a',d:'1'}});await new Promise(r=>setTimeout(r,o.gap));CUR.T=T;CUR.b=build(T);A.sc({dataset:{mid:o.mid,side:'b',d:'1'}});
  await new Promise(r=>setTimeout(r,9000));const row=window.__DB.tournament.find(x=>x.id===o.tid);const d=row.data.results[o.mid]||{};return {local:T.results[o.mid].sa+':'+T.results[o.mid].sb,db:d.sa+':'+d.sb}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def page():
        pg=b.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(1000)
        pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1300)
        pg.evaluate(SLOW);return pg
    for echo,gap in (('none',800),('late',1600),('early',2600),('none',150),('late',3600)):
        pg=page();o=pg.evaluate(PREP);o.update({'lat':2500,'echo':echo,'gap':gap});r=pg.evaluate(RUN,o)
        if not (r['right'] and r['localDone'] and r['dbDone'] and '0' not in r['timeline'] and not r['eerr']):bad.append(f'завершение через {gap} мс после счёта ({echo}): '+json.dumps(r,ensure_ascii=False)[:300])
        pg.close()
    for echo,gap in (('none',1200),('late',2400)):
        pg=page();o=pg.evaluate(PREP);o.update({'lat':2500,'echo':echo,'gap':gap});r=pg.evaluate(RUN2,o)
        if not (r['local']=='1:1' and r['db']=='1:1'):bad.append(f'счёт через {gap} мс во время записи ({echo}): '+json.dumps(r,ensure_ascii=False))
        pg.close()
    print(('finish_race ok' if not bad else 'FINISH_RACE FAIL '+'; '.join(bad)),errs);b.close()
