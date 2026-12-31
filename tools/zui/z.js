/* ===== Новый вид страниц (макет v5, 18.12.2026). Экраны, заменённые целиком (главная, клубы, клуб, тренеры, календарь, тарифы, игрок), живут только здесь; турнир и кабинет перекладывают прежнюю разметку в новую шапку. ===== */
const Z_NAMES=['renderHome','renderClubs','renderClub','renderCoaches','renderCoach','renderRating','renderCal','renderPrice','renderPlayer','renderCabinet','renderCounter','renderT','renderResult','renderSheet','renderCreate','cabRows'];
var renderHome,renderClubs,renderClub,renderCoaches,renderCoach,renderCal,renderPrice,renderPlayer,cabRows; /* прежних версий этих экранов больше нет — объявляем имена здесь */
const Z_OLD={};Z_NAMES.forEach(n=>Z_OLD[n]=window[n]);
const zOn=h=>(!ADM||/^p-/.test(h))&&!/^(tablo-|s-|g-|admin|pult-|reset$)/.test(h)&&!(h.startsWith('t-')&&zTno(h))&&!/access_token=|type=recovery|error_code=|error=/.test(h)&&!((h==='cabinet'||h==='create')&&S.admin&&!S.session)&&!(h==='schet'&&typeof CT!=='undefined'&&CT&&!CT.setup);
const zTno=h=>{const T=S.tournaments.find(t=>t.id===h.slice(2));return!!T&&!isPub(T)&&!isOwner(T)};
const zYr=()=>almatyToday().slice(0,4);
const zPl=(n,f)=>n+' '+plW3(n,f);
const zBand=(inner,cls)=>`<section class="z-band${cls?' '+cls:''}"><div class="z-w">${inner}</div></section>`;
const zBack=(href,t)=>`<a class="z-bk" href="${href}">${ZI.back}${esc(t)}</a>`;
const zCta=(b,p)=>`<section class="z-cta"><div><b>${b}</b><p>${p}</p></div><a class="z-btn" href="https://wa.me/77764308322" target="_blank" rel="noopener">${ZI.wa}Написать в WhatsApp</a></section>`;
/* строка турнира в списке: главная, страница клуба, кабинет */
function zTDate(T){const ls=liveSince(T);if(ls)return`<span class="d"><b>${esc(ls.since)}</b><small>${esc(ls.day)}</small></span>`;
  const wd=T.date?WD[new Date(T.date+'T00:00').getDay()]:'';const days=T.dateEnd&&T.dateEnd!==T.date?(Math.round((new Date(T.dateEnd)-new Date(T.date))/864e5)+1)+' дн.':wd;
  return`<span class="d"><b>${T.date?esc(fdates(T).replace(' '+zYr(),'')):'—'}</b><small>${esc([T.time,days].filter(Boolean).join(' · '))}</small></span>`}
function zTRes(T,b,kind,o){o=o||{};
  if(o.tag)return`<span class="r"><em class="z-chip warn">${o.tag}</em></span>`;
  if(kind==='live'){const pl=b.all.filter(m=>m.state!=='bye'),dn=pl.filter(m=>m.state==='done').length,pc=pl.length?Math.round(dn*100/pl.length):0;
    /* 20.12.2026: ход турнира — полоска с процентом, как на прежней главной; на телефоне «идёт» стоит справа сверху */
    return`<span class="r lvr"><em class="z-chip lv"><i></i>идёт</em>${!T.match&&pl.length?`<span class="z-prg" title="Сыграно ${dn} из ${pl.length} встреч"><span class="pl-pb"><u style="width:${pc}%"></u></span><span class="z-pr"><b>${pc}%</b><i> · ${dn} из ${pl.length}</i></span></span>`:''}</span>`}
  if(kind==='soon')return`<span class="zx"><span class="z-btn l2 s">${o.btn||'Подробнее'}</span></span>`;
  if(b&&(b.stop||T.stopAt))return`<span class="r"><em>отбор ·</em><span>вышли ${(T.stopAt||'')||(typeof stQuals==='function'?stQuals(T).length:'')}</span></span>`;
  const w=b&&b.places&&b.places[0]&&b.places[0].ids[0];
  return w?`<span class="r"><i class="z-tro">${ZI.trophy}</i><b>${esc(pname(T,P(w)))}${vfS(T,P(w))}</b></span>`:'<span class="r"><em>—</em></span>'}
function zTRow(T,b,kind,o){o=o||{};const c=club(T.clubId);const kg=clubCtry({city:T.city||c.city})==='KG';
  const fl=kg?'<img class="h-fl" src="/flags/kg.svg" alt="Кыргызстан" title="Кыргызстан" width="20" height="15">':'';
  const ds=[T.match?'Встреча':'',T.discipline].filter(Boolean).join(' · ');
  /* 21.12.2026: на телефоне под названием одна серая строка «клуб · город · дисциплина» (улица и значок — только на компьютере) */
  let pl='';if(o.place){const v=tVen(T),cy=T.city||c.city;const st=v&&v.id?(club(v.id).address||''):v?'':tAddr(T);pl=`<span class="p">${ZI.pin}<b>${esc((v&&v.name)||c.name||'—')}</b>${cy||st?`<span class="ci">· ${esc(cy||st)}</span>`:''}${cy&&st?`<span class="ad">, ${esc(st)}</span>`:''}${ds?`<span class="ds">· ${esc(ds)}</span>`:''}</span>`}
  if(o.pt){const p=ptOf(T);pl=`<span class="p">${ZI.pin}<span>${esc(p?p.name:'—')}</span></span>`}
  return`<a class="z-lr tr ${o.cls||''}" href="#t-${T.id}">${zTDate(T)}<span class="t"><b>${fl}${esc(T.title||'Без названия')}${rTag(T)||''}</b><small>${esc(ds)}</small></span>${pl}<span class="n z-num">${T.match&&T.status!=='reg'?mScoreH(T):T.players.length+ZI.ppl}</span>${zTRes(T,b,kind,o)}${o.go?`<span class="zgo">${ZI.chev}</span>`:''}</a>`}
const zTHead=(last,cls,place)=>`<div class="z-lh ${cls||''}"><span>Дата</span><span>Турнир</span>${place?`<span>${place==='pt'?'Точка':'Место'}</span>`:''}<span>Игроки</span><span>${last}</span></div>`;

/* 23.12.2026: «Завершённые» — по дням: название, победитель (у отбора — сколько вышло), место и число игроков. Разметка одна: на компьютере турнир в одну строку, на телефоне столбиком */
function zDone(list){
  const sub=x=>!!(x.b.stop||x.T.stopAt),k=x=>(x.T.date||'')+'|'+(x.T.dateEnd&&x.T.dateEnd!==x.T.date?x.T.dateEnd:'');
  const gs=new Map();list.forEach(x=>{const g=k(x);if(!gs.has(g))gs.set(g,[]);gs.get(g).push(x)});
  return[...gs.values()].map(g=>{const T0=g[0].T,rng=T0.dateEnd&&T0.dateEnd!==T0.date,n=rng?Math.round((new Date(T0.dateEnd)-new Date(T0.date))/864e5)+1:0;
    const day=T0.date?`<b>${esc(fdates(T0).replace(' '+zYr(),''))}</b><span>${rng?zPl(n,['день','дня','дней']):WDL[new Date(T0.date+'T00:00').getDay()].toLowerCase()}</span>`:'<b>Без даты</b>';
    return`<div class="dn-d">${day}</div><div class="dn-g">${[...g].sort((x,y)=>sub(x)-sub(y)).map(({T,b})=>{const c=club(T.clubId),v=tVen(T),cy=T.city||c.city;
      let r='';if(sub({T,b})){const q=+T.stopAt||stQuals(T).length;if(q)r=`<span class="dn-r q">Отбор: ${q} ${plW(q,['вышел','вышли','вышли'])} в олимпийку</span>`}
      else{const w=b.places&&b.places[0]&&b.places[0].ids[0],W=w&&(T.players.find(p=>p.id===w)||{});if(W){const cc=T.category==='Международный'&&CTRY[String(W.country||'').trim().toLowerCase()];
        r=`<span class="dn-r"><i class="z-tro">${ZI.trophy}</i><span>${esc(pname(T,P(w)))}</span>${cc?`<img src="/flags/${cc}.svg" alt="${esc(W.country)}" width="18" height="14">`:''}</span>`}}
      return`<a class="dn-c" href="#t-${T.id}"><span class="dn-t"><b>${clubCtry({city:cy})==='KG'?'<img class="h-fl" src="/flags/kg.svg" alt="Кыргызстан" width="20" height="15">':''}${esc(T.title||'Без названия')}${rTag(T)||''}</b>${ZI.chev}</span>${r}<span class="dn-p"><span>${esc([(v&&v.name)||c.name,cy].filter(Boolean).join(', '))}</span><span class="z-num">${T.match?mScoreH(T):`<i role="img" aria-label="${partW(T,T.players.length)}">${ZI.ppl}${T.players.length}</i>`}</span></span></a>`}).join('')}</div>`}).join('')}

/* остановленный турнир стоит в списке по дню остановки, а не начала */
const zEnd=T=>(T.halt&&T.dateEnd)||T.date||'';
/* ---------- Главная ---------- */
renderHome=function(){
  const all=S.tournaments.filter(inList).map(T=>({T,b:T.status==='reg'?null:build(T)}));
  const live=all.filter(x=>x.T.status==='live'&&!x.b.finished).sort((x,y)=>(y.T.date||'').localeCompare(x.T.date||''));
  const kzToday=new Date(Date.now()+5*36e5).toISOString().slice(0,10);
  const soon=all.filter(x=>x.T.status==='reg'&&!(x.T.date&&(x.T.dateEnd||x.T.date)<kzToday)).sort((x,y)=>(x.T.date||'').localeCompare(y.T.date||''));
  const done=all.filter(x=>x.b&&x.b.finished).sort((x,y)=>zEnd(y.T).localeCompare(zEnd(x.T)));
  const more=UI.homeMore;const dn=more?done:done.slice(0,10);
  const nClubs=S.clubs.filter(c=>c.name&&!isOrg(c)&&!testHidden(c.id)).length;
  const nPl=new Set(all.filter(x=>x.b).flatMap(x=>(x.T.players||[]).map(p=>p.id))).size,nT=all.filter(x=>x.b&&!x.T.parent).length;
  const hero=`<section class="z-band hm-b"><div class="z-w"><h1>Бильярдные турниры Казахстана</h1><p>Турнирные сетки для русского бильярда: удобно клубу, понятно игроку</p>
  <div class="hm-fw"><div class="hm-f">${ZI.srch}<input id="pq" type="search" autocomplete="off" spellcheck="false" autocorrect="off" placeholder="Игрок, турнир или клуб" aria-label="Поиск: игрок, турнир или клуб" value="${esc(UI.pq||'')}">${S.session?`<button type="button" data-act="newT">${ZI.plus}Новый турнир</button>`:`<button type="button" data-act="findGo">Найти</button>`}</div><div id="find-res"></div></div>
  <div class="hm-st"><span><b>${nT}</b> ${plW(nT,['турнир','турнира','турниров'])}</span><span><b>${nPl}</b> ${plW(nPl,['игрок','игрока','игроков'])}</span><a href="#clubs"><b>${nClubs}</b> клуб${plural(nClubs)}</a></div></div></section>`;
  const join=S.session?'':zCta('Проводите бильярдные турниры?','Подключите клуб — сетка, счёт и столы онлайн. Первый месяц бесплатно.');
  const spons=`<section class="hm-sp"><p>Спонсоры</p><div><img src="/sponsors/chimba.svg" alt="Chimba" loading="lazy"><img src="/sponsors/pro-billiards-kazakhstan.png" alt="Pro Billiards Kazakhstan" loading="lazy"></div></section>`;
  const card=(t,n,head,rows,extra,live)=>`<section class="z-card hm-c${live?' hm-live':''}${head==null?'':' hm-dn'}"><div class="hm-lt"><b>${live?'<i class="lv-dot"></i>':''}${t}</b><span>${n}</span></div>${head?zTHead(head,'hm-r',1):''}${rows}${extra||''}</section>`; /* head==null — без строки с названиями столбцов (короткие блоки) */
  const cards=[live.length?card('Сейчас идут',live.length,null,live.map(x=>zTRow(x.T,x.b,'live',{place:1,cls:'hm-r'})).join(''),'',1):'',
    soon.length?card('Скоро',soon.length,null,soon.map(x=>zTRow(x.T,null,'soon',{place:1,cls:'hm-r'})).join('')):'',
    done.length?card('Завершённые',done.length,'',`<div class="dn-l">${zDone(dn)}</div>`,done.length>10?`<button class="z-more" data-act="homeMore">${more?'Свернуть':'Показать все'}</button>`:''):''].filter(Boolean);
  if(!cards.length)cards.push(`<section class="z-card hm-c hm-e">${S.session?'Турниров пока нет.<br><br><button class="z-btn" data-act="newT">'+ZI.plus+'Создать первый турнир</button>':'Турниров пока нет. Они появятся здесь, когда клубы их создадут.'}</section>`);
  return hero+`<div class="z-w hm-w">${cards.join('')}${rkBanner()}${join}${spons}</div>`};

/* ---------- Клубы ---------- */
function zClubCard(c){const ps=ptsOf(c);const ts=S.tournaments.filter(t=>t.clubId===c.id&&!t.parent&&isPub(t));
  const nx=ts.filter(t=>(t.status==='reg'&&(t.date||'9')>=kzDay(0))||(t.status==='live'&&!build(t).finished)).sort((a,b)=>(a.date||'').localeCompare(b.date||''))[0];
  const nDone=ts.filter(t=>t.status==='done'||build(t).finished).length;
  const meta=[c.tables?zPl(c.tables,['стол','стола','столов']):'',nDone?zPl(nDone,['турнир','турнира','турниров']):''].filter(Boolean).join(' · ');
  const tel=c.phone?'tel:'+esc(c.phone.replace(/[^+\d]/g,'')):'';const X=' target="_blank" rel="noopener"';
  const a=(c.phone?`<a class="cl-wa" href="${waLink(c.phone)}"${X}>${ZI.wa}WhatsApp</a><a class="cl-i" href="${tel}" aria-label="Позвонить" title="Позвонить">${ZI.phone}</a>`:'')+(c.address&&!ps?`<a class="cl-i" href="${gisLink(c)}"${X} aria-label="Открыть в 2ГИС" title="Открыть в 2ГИС">${ZI.map}</a>`:'')+(c.instagram?`<a class="cl-i" href="${esc(instaLink(c.instagram))}"${X} aria-label="Instagram" title="Instagram">${ZI.ig}</a>`:'');
  return`<div class="cl-c"><a class="cl-nm" href="#c-${c.id}"><i class="z-av${c.logo?' im':''}">${avHTML(c)}</i><span><b>${esc(c.name)}</b>${meta?`<em>${esc(meta)}</em>`:''}</span>${ZI.chev}</a>
  ${ps?`<a class="cl-pl" href="#c-${c.id}">${ZI.pin}<b>${esc(c.city||'')}</b><span>· ${zPl(ps.length,['адрес','адреса','адресов'])}</span></a>`:c.address||c.city?`<a class="cl-pl" href="${gisLink(c)}"${X}>${ZI.pin}<b>${esc(c.city||'')}</b>${c.address?`<span>· ${esc(c.address)}</span>`:''}</a>`:''}
  ${whLine(c)}${nx?`<a class="cl-nx${nx.status==='live'?' lv':''}" href="#t-${nx.id}"><em>${nx.status==='live'?'Идёт':'Скоро'}</em><span>${esc(nx.title)}</span></a>`:''}
  ${a?`<div class="cl-a">${a}</div>`:'<div class="cl-no">Контакты не указаны</div>'}</div>`}
renderClubs=function(){const all0=clubOrd(S.clubs.filter(c=>c.name&&!isOrg(c)&&!testHidden(c.id)));const ctrs=['KZ','KG'].filter(k=>all0.some(c=>clubCtry(c)===k));const ct=ctrs.includes(UI.cctry)?UI.cctry:'';const all=all0.filter(c=>!ct||clubCtry(c)===ct);
  const cities=[...new Set(all.map(c=>c.city).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'ru'));
  const cf=UI.ccity&&cities.includes(UI.ccity)?UI.ccity:'';const cs=all.filter(c=>!cf||c.city===cf);
  const sub=zPl(all.length,['клуб','клуба','клубов'])+(cities.length>1?' в '+zPl(cities.length,['городе','городах','городах']):'');
  const chips=(cities.length>1?`<div class="cl-ch">${['',...cities].map(x=>`<button class="${cf===x?'on':''}" data-act="cCity" data-v="${esc(x)}">${x?esc(x):'Все города'}</button>`).join('')}</div>`:'');
  const ctry=ctrs.length>1?`<div class="cl-ch cl-ct" role="tablist">${['',...ctrs].map(k=>`<button role="tab" class="${ct===k?'on':''}" data-act="cCtry" data-v="${k}">${k?CTRY_N[k]:'Все страны'}</button>`).join('')}</div>`:'';
  return zBand(`<div class="z-ph cl-hd"><div class="tx"><h1>Клубы</h1><p class="sub">${sub}</p>${ctry}</div>${chips}</div>`)+
  `<div class="z-w">${cs.length?`<div class="cl-g">${cs.map(zClubCard).join('')}</div>`:'<div class="z-card p zm-e">Клубов пока нет</div>'}${zCta('Вашего клуба нет в списке?','Подключите клуб — сетка, счёт и столы онлайн. Первый месяц бесплатно.')}</div>`};

/* ---------- Страница клуба ---------- */
/* 28.12.2026: «визитка» — слева карточка клуба (адрес, часы, цены, контакты), справа турниры. Вид — макет, вариант 1 */
function cvRow(x,kind,ps,org){const{T,b}=x,c=club(T.clubId),v=tVen(T),p=ps?ptOf(T):null;
  const pn=p?ptShort(c,p):v?[v.name,T.city].filter(Boolean).join(', '):org?T.city||'':'';
  let r='';if(kind==='done'){const w=b.places&&b.places[0]&&b.places[0].ids[0];const q=b.stop||T.stopAt?+T.stopAt||stQuals(T).length:0;
    r=q?`<span class="w q">Отбор: ${q} ${plW(q,['вышел','вышли','вышли'])} в олимпийку</span>`:w?`<span class="w"><i class="z-tro">${ZI.trophy}</i><span>${esc(pname(T,P(w)))}</span></span>`:''}
  else if(pn)r=`<span class="w pl">${ZI.pin}<span>${esc(pn)}</span></span>`;
  const ds=[T.match?'Встреча':'',T.discipline,kind==='done'?pn:''].filter(Boolean).join(' · ');
  return`<a href="#t-${T.id}">${zTDate(T)}<span class="t"><b>${esc(T.title||'Без названия')}${rTag(T)||''}</b><small>${esc(ds)}</small></span>${r||'<span class="w e"></span>'}<span class="n z-num">${T.match&&T.status!=='reg'?mScoreH(T):T.players.length+ZI.ppl}</span><span class="cv-go">${ZI.chev}</span></a>`}
// +77477049193 → +7 747 704 91 93; другие номера — как записаны
const telF=p=>{let d=String(p||'').replace(/\D/g,'');if(d.length===11&&(d[0]==='8'||d[0]==='7'))d=d.slice(1);else if(d.length!==10)return String(p||'');return`+7 ${d.slice(0,3)} ${d.slice(3,6)} ${d.slice(6,8)} ${d.slice(8)}`};
renderClub=function(c){const org=isOrg(c),ps=ptsOf(c);
  const all=S.tournaments.filter(t=>inList(t)&&(t.clubId===c.id||(!org&&t.venueId===c.id&&isOrg(club(t.clubId))))).map(T=>({T,b:T.status==='reg'?null:build(T)}));
  const live=all.filter(x=>x.T.status==='live'&&!x.b.finished).sort((x,y)=>(y.T.date||'').localeCompare(x.T.date||''));
  const soon=all.filter(x=>x.T.status==='reg'&&(x.T.date||'9')>=kzDay(0)).sort((x,y)=>(x.T.date||'').localeCompare(y.T.date||''));
  const gone=all.filter(x=>x.T.status==='reg'&&(x.T.date||'9')<kzDay(0)).sort((x,y)=>(y.T.date||'').localeCompare(x.T.date||''));
  // в один день финал выше отборов
  const sub=x=>!!(x.b.stop||x.T.stopAt);const done=all.filter(x=>x.b&&x.b.finished).sort((x,y)=>zEnd(y.T).localeCompare(zEnd(x.T))||sub(x)-sub(y));
  const X=' target="_blank" rel="noopener"',tel=p=>esc(String(p||'').replace(/[^+\d]/g,''));const fl=floorRanges(c),nt=org?0:+c.tables||0;
  const tb=n=>zPl(n,['стол','стола','столов']).replace(' ','\u00a0');const own=whOwn(c),wx=whOf(c),st=own?null:whSt(c,wx);
  const ln=(i,t)=>`<div>${i}<span>${t}</span></div>`;
  const info=[c.city||(c.address&&!org&&!ps)?ln(ZI.pin,esc([c.city,org||ps?'':c.address].filter(Boolean).join(', '))):'',c.phone?ln(ZI.phone,esc(telF(c.phone))):'',nt?ln(IC.tbl,tb(nt)+(ps?' в '+zPt(ps.length).replace('точка','точке').replace(/точ(ки|ек)$/,'точках'):fl&&fl.length>1?', '+zalW(fl.length):'')):'',wx&&wx.h&&!own?ln(WHI,whTxt(wx)):''].join('');
  const adr=ps?`<div class="cv-ad">${ps.map(p=>`<div>${ZI.pin}<span><b>${esc(ptShort(c,p))}</b><small>${esc([p.address,tb(+p.tables||0)].filter(Boolean).join(' · '))}</small>${p.phone?`<a href="tel:${tel(p.phone)}">${esc(telF(p.phone))}</a>`:''}${whCard(c,p.id)}</span>${p.address?`<a class="g" href="${gisLink({city:c.city,address:p.address})}"${X}>2ГИС</a>`:''}</div>`).join('')}</div>`:'';
  const wa=k=>`<a class="z-btn ${k||''}" href="${waLink(c.phone)}"${X}>${ZI.wa}Написать в WhatsApp</a>`;
  const lk=(h,i,t,x)=>`<a class="z-btn l2 s" href="${h}"${x?X:''}>${i}${t}</a>`;
  const links=(c.phone?lk('tel:'+tel(c.phone),ZI.phone,'Позвонить'):'')+(c.instagram?lk(esc(instaLink(c.instagram)),ZI.ig,'Instagram',1):'')+(c.tiktok?lk(esc(ttLink(c.tiktok)),ZI.tt,'TikTok',1):'')+(c.youtube&&okUrl(c.youtube)?lk(esc(c.youtube),ZI.play,'YouTube',1):'')+(c.address&&!org&&!ps?lk(gisLink(c),ZI.map,'2ГИС',1):'');
  const prices=wx&&wx.p.length&&!own?`<h3>Цена за час</h3>${whPrices(c,wx,!st||st.on)}${whAt(c)?`<p class="wh-n">Обновлено ${fdate(whAt(c))}</p>`:''}`:'';
  const side=`<aside class="z-card cv-side"><div class="cv-logo${c.logo?' im':''}">${avHTML(c)}</div><h1>${esc(c.name)}</h1>${org?'<div class="cv-or">Организатор турниров</div>':''}${st?`<div class="cv-op${st.on?'':' no'}"><i></i>${st.t}</div>`:''}<div class="cv-in">${info}</div>${adr}${c.phone?wa('cv-full'):''}${links?`<div class="cv-lk">${links}</div>`:''}${prices}</aside>`;
  const sec=(t,L,kind)=>{if(!L.length)return'';const lim=kind==='done'&&UI.cvAll!==c.id&&L.length>12?10:L.length;return`<section><h2 class="z-h">${t} <span>${L.length}</span></h2><div class="z-card cv-ls">${L.slice(0,lim).map(x=>cvRow(x,kind,ps,org)).join('')}</div>${lim<L.length?`<button class="z-btn cv-more" data-act="cvAll" data-id="${c.id}">Показать все ${zPl(L.length,['турнир','турнира','турниров'])}</button>`:''}</section>`};
  const pr=x=>{const pl=x.b.all.filter(m=>m.state!=='bye');return[pl.filter(m=>m.state==='done').length,pl.length]};
  const liveC=live.map(x=>{const{T}=x,[d,n]=pr(x),p=ps?ptOf(T):null,v=tVen(T);const ls=liveSince(T);return`<div class="z-card cv-lv"><div class="h"><div><span class="s"><i></i>Сейчас идёт${ls?' '+esc(ls.since):''}</span><b>${esc(T.title||'Без названия')}</b><p>${esc([T.match?'Встреча':'',T.discipline,p?ptShort(c,p):v?v.name:'',T.match?'':partW(T,T.players.length)].filter(Boolean).join(' · '))}</p></div><a class="z-btn" href="#t-${T.id}">${T.match?'Открыть':'Смотреть сетку'}</a></div>${n&&!T.match?`<div class="br"><i style="width:${Math.round(d*100/n)}%"></i></div><div class="bt">Сыграно ${d} из ${zPl(n,['встречи','встреч','встреч'])}</div>`:''}</div>`}).join('');
  const lw=live.length?null:done.find(x=>!sub(x)&&!x.T.match&&x.b.places&&x.b.places[0]&&x.b.places[0].ids[0]);let win='';
  if(lw){const T=lw.T,w=lw.b.places[0].ids[0],W=T.players.find(p=>p.id===w)||{},nm=pname(T,P(w));win=`<div class="z-card cv-win"><span class="cv-av">${pAv(W,nm)}</span><div><small>Последний победитель</small><b>${esc(nm)}</b><span>${esc(T.title||'')} · ${esc(fdates(T).replace(' '+zYr(),'').replace(/ /g,'\u00a0'))}</span></div><a class="z-btn l2" href="#t-${T.id}">Смотреть сетку</a></div>`}
  const play=!live.length&&!soon.length&&c.phone?`<div class="z-card cv-play"><div><b>${org?'Хотите сыграть в турнире?':'Хотите сыграть в этом клубе?'}</b><span>Напишите, и вам подскажут, когда следующий турнир</span></div>${wa()}</div>`:'';
  const none=!all.length&&!play?`<div class="z-card p zm-e">${org?'Организатор':'Клуб'} пока не проводил турниров на kazbilliard.</div>`:'';
  const bk=backTo('c-'+c.id);
  return`<div class="z-w cv-pg">${zBack(bk[0],bk[1])}<div class="cv-2">${side}<div class="cv-main">${liveC}${win}${none}${sec('Скоро',soon,'soon')}${sec('Прошедшие',done,'done')}${sec('Не состоялись',gone,'gone')}${play}</div></div></div>`};

/* ---------- Обучение: видеоуроки для клубов (YouTube, доступ по ссылке) ---------- */
const LESSONS=[['Как создать турнир','Название, дата, дисциплина и сетка','0:49','9FvgZFAsRCU'],['Участники','Игроки из базы, новые игроки и лист ожидания','0:45','34yBVnUS9Ec'],['Жеребьёвка и сетка','Как провести, отменить и выбрать вид сетки','1:20','hN1TtbBk6KY'],['Столы и матч','Вызов пары, счёт и опоздавший игрок','1:45','6p23zA-KdhI'],['Итоги турнира','Места, картинка с итогами и закрытие турнира','0:57','CD8X51C-rgQ'],['Два отбора, финал и фора','Когда в турнире игроки разного уровня','2:30','8UZGmQfpHBg']];
function renderLessons(){const me=S.session?club(S.session):null;
  return zBand((me?zBack('#cabinet','Кабинет клуба'):zBack('#home','Все турниры'))+`<div class="z-ph"><div class="tx"><h1>Обучение</h1><p class="sub">Шесть коротких уроков: как провести турнир от начала до итогов</p></div></div>`)+
  `<div class="z-w"><div class="ls-g">${LESSONS.map(([t,d,tm,v],i)=>`<a class="ls-c" href="https://youtu.be/${v}" target="_blank" rel="noopener" data-act="lsPlay" data-i="${i}"><span class="ls-ph"><img src="/img/uroki/${i+1}.jpg" alt="" width="960" height="540"${i>2?' loading="lazy"':''}><span class="ls-pl"><svg viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="m6 3 14 9-14 9V3z"/></svg></span></span><span class="ls-b"><small>Урок ${i+1} · ${tm}</small><b>${t}</b><em>${d}</em></span></a>`).join('')}</div>${zCta('Остались вопросы?','Напишите нам — поможем провести первый турнир.')}</div>`}
function lessonHTML(i){const [t,,,v]=LESSONS[i],nx=LESSONS[i+1];
  return`<div class="lsv" role="dialog" aria-modal="true" aria-label="Урок ${i+1}. ${t}"><div class="lsv-h"><div><small>Урок ${i+1} из ${LESSONS.length}</small><b>${t}</b></div><button class="x" data-act="close" aria-label="Закрыть">×</button></div>
  <div class="lsv-v"><iframe src="https://www.youtube-nocookie.com/embed/${v}?autoplay=1&rel=0&playsinline=1" title="Урок ${i+1}. ${t}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
  <div class="lsv-f"><a href="https://youtu.be/${v}" target="_blank" rel="noopener">Открыть на YouTube</a>${nx?`<button class="btn blue" data-act="lsPlay" data-i="${i+1}">Следующий урок</button>`:'<button class="btn blue" data-act="close">Готово</button>'}</div></div>`}

/* ---------- Тренеры ---------- */
const zCoHow=c=>c.ind&&c.grp?'Индивидуально и в группах':c.ind?'Индивидуально':c.grp?'В группах':'';
renderCoaches=function(){const hd=sub=>zBand(`<div class="z-ph cl-hd"><div class="tx"><h1>Тренеры</h1><p class="sub">Тренеры по бильярду в Казахстане</p></div>${sub||''}</div>`);
  if(S.coaches===undefined){loadCoaches();return hd()+'<div class="z-w"><div class="z-card p zm-e" style="margin-top:20px" role="status">Загружаем тренеров…</div></div>'}
  const all=S.coaches;const cities=[...new Set(all.map(c=>c.city).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'ru'));const cf=UI.cocity&&cities.includes(UI.cocity)?UI.cocity:'';const cs=all.filter(c=>!cf||c.city===cf);
  const chips=cities.length>1?`<div class="cl-ch">${['',...cities].map(x=>`<button class="${cf===x?'on':''}" data-act="coCity" data-v="${esc(x)}">${x?esc(x):'Все города'}</button>`).join('')}</div>`:'';
  const card=c=>{const u=c.unit==='курс'?' за курс':' / '+c.unit;const pr=[c.ind&&c.p_ind,c.grp&&c.p_grp].filter(Boolean);const mn=pr.length?Math.min(...pr):0;const n=(c.students||[]).length;
    return`<a class="tn-c" href="#co-${esc(c.id)}"><i class="tn-ph">${coAv(c)}</i><div class="tn-b"><div class="tn-t"><span><b>${esc(c.name)}</b><em>${esc([c.rank,c.city].filter(Boolean).join(' · '))}</em></span>${ZI.chev}</div>
    <p class="tn-ln">${esc([zCoHow(c),n?zPl(n,['воспитанник','воспитанника','воспитанников']):''].filter(Boolean).join(' · '))}</p>${mn?`<div class="tn-pr">${pr.length>1?'от ':''}<b>${fMoney(mn)}</b>${u}</div>`:''}</div></a>`};
  return hd(chips)+`<div class="z-w">${cs.length?`<div class="tn-g">${cs.map(card).join('')}</div>`:'<div class="z-card p zm-e" style="margin-top:20px">Тренеров пока нет</div>'}${zCta('Вы тренер?','Расскажите о себе и своих воспитанниках — добавим вашу карточку.')}</div>`};
renderCoach=function(id){const wait=t=>zBand(zBack('#coaches','Все тренеры')+`<div class="z-ph"><div class="tx"><h1>Тренер</h1></div></div>`)+`<div class="z-w"><div class="z-card p zm-e" style="margin-top:20px" role="status">${t}</div></div>`;
  if(S.coaches===undefined){loadCoaches();return wait('Загружаем…')}
  const c=S.coaches.find(x=>x.id===id);if(!c)return wait('Тренер не найден. <a href="#coaches" style="color:var(--blue-i)">Все тренеры</a>');
  const ps=pStats();const cl=c.club_id?club(c.club_id):null;const own=c.player_id&&ps[c.player_id];const u=c.unit==='курс'?' за курс':' / '+c.unit;const X=' target="_blank" rel="noopener"';
  const meta=[c.rank?`<span>${ZI.medal}${esc(c.rank)}</span>`:'',c.city||(cl&&cl.name)?`<span>${ZI.pin}${[c.city?esc(c.city):'',cl&&cl.name?`клуб <a href="#c-${cl.id}">${esc(cl.name)}</a>`:''].filter(Boolean).join(' · ')}</span>`:'',zCoHow(c)?`<span>${zCoHow(c)}</span>`:'',c.disc.length?`<span>${c.disc.map(esc).join(', ')}</span>`:''].join('');
  const acts=(c.phone?`<a class="z-btn" href="${waLink(c.phone)}"${X}>${ZI.wa}WhatsApp</a>`:'')+(c.instagram?`<a class="z-btn g sq" href="${esc(instaLink(c.instagram))}"${X} aria-label="Instagram" title="Instagram">${ZI.ig}</a>`:'')+(c.tiktok?`<a class="z-btn g sq" href="${esc(ttLink(c.tiktok))}"${X} aria-label="TikTok" title="TikTok">${ZI.tt}</a>`:'');
  const pr=(l,v)=>`<div><dt>${l}</dt><dd><b>${fMoney(v)}</b><small>${u}</small></dd></div>`;const prices=(c.ind&&c.p_ind?pr('Персональная',c.p_ind):'')+(c.grp&&c.p_grp?pr('Групповая',c.p_grp):'');
  const ab=c.about?esc(c.about).split(/\n+/).map(x=>x.trim().replace(/[.;]$/,'')).filter(Boolean):[];
  const st=c.students.map(x=>({...x,s:ps[x.id]||{n:0,w:0}})).sort((a,b)=>a.name.localeCompare(b.name,'ru'));
  const row=x=>`<div class="z-lr ch-r z-num"><span class="ch-nm"><i class="z-av">${esc(ini(fio(x.name)))}</i><span><b>${esc(fio(x.name))}</b><small>${esc([x.rank==='б/р'?'':x.rank,x.city].filter(Boolean).join(' · '))}</small></span></span>${x.s.n?`<span>${x.s.n}</span><span>${x.s.w}</span><span>${Math.round(x.s.w*100/x.s.n)}</span>`:'<span class="ch-0">0</span><span class="ch-0">0</span><span class="ch-0">—</span>'}</div>`;
  const left=[ab.length?`<section><h2 class="z-h">О тренере</h2><div class="z-card"><ul class="ch-ab">${ab.map(x=>`<li>${x}</li>`).join('')}</ul></div></section>`:'',
    st.length?`<section><h2 class="z-h">Воспитанники <span>${st.length}</span></h2><div class="z-card"><div class="z-lh ch-r"><span>Игрок</span><span>Матчи</span><span>Победы</span><span>% побед</span></div>${st.map(row).join('')}</div><p class="z-foot">В таблице только матчи турниров, которые прошли на kazbilliard. Игры на других турнирах сюда не входят.</p></section>`:''].join('');
  const right=[prices?`<section><h2 class="z-h">Стоимость занятий</h2><div class="z-card p"><dl class="z-dl ch-prc">${prices}</dl></div></section>`:'',own&&own.n?`<section><h2 class="z-h">На kazbilliard</h2><div class="z-card p"><dl class="z-dl ch-prc"><div><dt>Матчи</dt><dd><b>${own.n}</b></dd></div><div><dt>Побед</dt><dd><b>${Math.round(own.w*100/own.n)}%</b></dd></div></dl></div></section>`:''].join('');
  return zBand(zBack('#coaches','Все тренеры')+`<div class="z-ph"><div class="av lg">${coAv(c)}</div><div class="tx"><h1>${esc(c.name)}</h1>${meta?`<div class="z-meta">${meta}</div>`:''}</div>${acts?`<div class="ac">${acts}</div>`:''}</div>`)+
  (left||right?`<div class="z-w z-cols ch-g"><div>${left}</div><div>${right}</div></div>`:'')};

/* ---------- Рейтинг ---------- */
const zRating0=renderRating;
renderRating=function(){const band=zBand(`<div class="z-ph"><div class="tx"><h1>Рейтинг</h1><p class="sub">Лучшие игроки Казахстана по рейтинговым турнирам</p></div></div>`);
  if(UI.rtFull)return band+`<div class="z-w zr-old">${zRating0().replace(/<div class="pg-h">[\s\S]*?<\/div>/,'')}</div>`;
  const rows=[[1,62],[2,54],[3,70],[4,48],[5,58]].map(([n,w])=>`<div><em>${n}</em><s></s><span><i style="width:${w}%"></i></span><u></u></div>`).join('');
  return band+`<div class="z-w"><div class="z-card rq-c"><div><em class="z-chip bl"><i></i>Скоро</em><h2>Здесь скоро будет рейтинг игроков</h2><p>Пока результаты игроков можно посмотреть в турнирах.</p><a class="z-btn" href="#home">Смотреть турниры</a></div><div class="rq-sk" aria-hidden="true">${rows}</div></div></div>`};

/* ---------- Календарь ФБС ---------- */
renderCal=function(){const hd=(y,meta)=>zBand(`<div class="z-ph"><div class="tx"><h1>Календарь соревнований${y?' '+y:''}</h1>${meta||''}</div></div>`);
  if(S.cal===undefined){loadCal();return hd()+'<div class="z-w"><div class="z-card p zm-e" style="margin-top:20px" role="status">Загружаем календарь…</div></div>'}
  const f=UI.calF||'',dsc=UI.calD||'';const flt=e=>!f||e.country===f;const dOk=(e,x)=>!x||(x==='Пирамида'?/пирамид/i.test(e.discipline):e.discipline===x);
  const N=calNext(S.cal);const nPast=S.cal.filter(e=>evPast(e)&&flt(e)&&dOk(e,dsc)).length;const L=S.cal.filter(e=>flt(e)&&dOk(e,dsc)&&(UI.calPast||!evPast(e)));
  const groups={};L.forEach(e=>{const k=e.d1?e.d1.slice(0,7):'z';(groups[k]=groups[k]||[]).push(e)});const ks=Object.keys(groups).sort();
  const up=S.cal.filter(e=>!evPast(e));const Y=(N?N.d1:(up.find(e=>e.d1)||{d1:almatyToday()}).d1).slice(0,4);
  const dl=[['Пирамида','p'],['Heyball','h'],['Пул','u'],['Снукер','s']].filter(([x])=>S.cal.some(e=>dOk(e,x)));
  const nk=up.filter(e=>e.country==='kz').length,no=up.length-nk;
  const row=e=>{const [b,sm]=calDate(e);const past=evPast(e);const exact=e.d1.length===10;const nx=N&&e.id===N.id;
    const band=exact?sm.split('–')[0]:e.d1?CMG[+e.d1.slice(5)-1]:'позже',body=exact?b:e.d1?'—':'?';
    let wd='';if(exact&&e.d1.slice(0,7)===e.d2.slice(0,7)){const x=new Date(e.d1+'T00:00'),y=new Date(e.d2+'T00:00');wd=e.d1===e.d2?WD[x.getDay()]:WD[x.getDay()]+'–'+WD[y.getDay()]}
    let chip='<span></span>';if(nx&&!past&&exact){const d=Math.max(0,Math.round((new Date(e.d1+'T00:00')-new Date(almatyToday()+'T00:00'))/864e5));chip=`<em class="z-chip bl">${d?'Через '+zPl(d,['день','дня','дней']):'Идёт сейчас'}</em>`}else if(past)chip='<em class="z-chip">Завершён</em>';else if(e.tag)chip=`<em class="z-chip">${esc(e.tag)}</em>`;
    const k=fcKey(e);const sub=[e.discipline?esc(calShort(e.title)):'',esc(e.place||'место уточняется')].filter(Boolean).join(' · ');
    return`<div class="fq-r${nx&&!past&&exact?' nx':''}${past?' past':''}"><span class="d"><b>${esc(body)}</b><small>${esc([exact?sm:band,wd].filter(Boolean).join(' · '))}</small></span><span class="t"><b><i class="fq-dt ${k==='p'?'':k==='x'?'n':k}"></i>${esc(e.discipline||e.title)}</b><small>${sub}</small></span>${chip}</div>`};
  const mon=k=>{const n=groups[k].length,nm=k==='z'?'Даты уточняются':CMN[+k.slice(5)-1][0].toUpperCase()+CMN[+k.slice(5)-1].slice(1)+(k.slice(0,4)!==Y?' '+k.slice(0,4):'');
    return`<section class="fq-m" id="fc-${k}"><h2 class="z-h"><b style="display:inline-block">${nm}</b> <span>${zPl(n,['турнир','турнира','турниров'])}</span></h2><div class="z-card">${groups[k].map(row).join('')}</div></section>`};
  const hh=k=>groups[k].length*64+62;const tot=ks.reduce((a,k)=>a+hh(k),0);let acc=0;const A=[],B=[];ks.forEach(k=>{(acc<tot/2?A:B).push(k);acc+=hh(k)});
  return hd(Y,`<div class="z-meta"><span>${zPl(up.length,['турнир','турнира','турниров'])}</span><span>${nk} в Казахстане</span><span>${no} за рубежом</span></div>`)+
  `<div class="z-w"><div class="fq-fl"><div class="z-seg" role="tablist">${[['','Все'],['kz','Казахстан'],['out','За рубежом']].map(([k,t])=>`<button role="tab" class="${f===k?'on':''}" aria-selected="${f===k}" data-act="calF" data-v="${k}">${t}</button>`).join('')}</div>
  <div class="fq-lg">${dl.map(([x,k])=>`<button class="${dsc===x?'on':''}" aria-pressed="${dsc===x}" data-act="calD" data-v="${x}"><i class="fq-dt ${k==='p'?'':k}"></i>${x}</button>`).join('')}</div></div>
  ${ks.length?`<div class="fq-g"><div>${A.map(mon).join('')}</div><div>${B.map(mon).join('')}</div></div>`:'<div class="z-card p zm-e" style="margin-top:20px">По этим фильтрам турниров нет</div>'}
  ${nPast?`<button class="z-more fq-pb" data-act="calPast">${UI.calPast?'Скрыть прошедшие':'Показать прошедшие · '+nPast}</button>`:''}
  <p class="z-foot" style="margin-top:20px">Источник — официальный календарь Федерации бильярдного спорта Республики Казахстан. Даты и места проведения могут меняться.</p></div>`};

/* ---------- Тарифы ---------- */
renderPrice=function(){const wa='https://wa.me/77764308322?text='+encodeURIComponent('Здравствуйте! Хочу подключить клуб к kazbilliard');const X=' target="_blank" rel="noopener"';
  const L=[...PLANS].sort((a,b)=>a.months-b.months);const base=(L.find(p=>p.months===1)||L[0]||{price:0}).price;const best=L.reduce((a,p)=>!a||p.price/p.months<a.price/a.months?p:a,null);
  const card=p=>{const pm=p.price/p.months,save=base&&p.months>1?Math.round(base*p.months-p.price):0,bs=p===best&&L.length>1;return`<div class="tf-c${bs?' best':''}">${bs?'<span class="tag">Выгоднее всего</span>':''}<div class="n">${esc(p.title)}</div><div class="p">${tg(p.price)}</div><div class="mo">${p.months>1?tg(pm)+' в месяц':'оплата помесячно'}</div>${save>0?`<em class="z-chip${bs?'':' ok'}">экономия ${tg(save)}</em>`:''}</div>`};
  const F=[[ZI.net,'Турнирная сетка','Верхняя и нижняя сетка, олимпийка, группы с плей-офф, круговая'],[ZI.dice,'Жеребьёвка одной кнопкой','Случайная, без лишних окон'],[ZI.edit,'Пульт для судьи','Счёт по партиям и шарам'],[ZI.tbl,'Столы онлайн','Кто за каким столом и кто следующий'],[ZI.play,'Табло для трансляции','Счёт поверх видео в OBS, меняется сам'],[ZI.print,'Протоколы','Готовые протоколы встреч для печати'],[ZI.users,'Страница клуба','Контакты, адрес и все турниры клуба'],[ZI.share,'Ссылка для игроков','Сетка и результаты открываются по ссылке']];
  const steps=[['Напишите в WhatsApp','Название клуба, город и почта'],['Получите вход','Создадим профиль клуба и пришлём пароль'],['Проводите турниры','Первый месяц — бесплатно']];
  const go=S.session?`https://wa.me/77764308322?text=${encodeURIComponent(`Здравствуйте! Хочу продлить подписку kazbilliard для клуба «${club(S.session).name}».`)}`:wa;
  return zBand(`<div class="z-ph"><div class="tx"><h1>Подписка для клубов</h1><p class="sub">Первый месяц — бесплатно. Дальше — подписка на клуб, без ограничений по турнирам и игрокам.</p></div><div class="ac"><a class="z-btn" href="${go}"${X}>${ZI.wa}${S.session?'Продлить в WhatsApp':'Подключить клуб'}</a></div></div>`)+
  `<div class="z-w"><div class="tf-g">${L.map(card).join('')}</div><p class="z-foot">Оплата Kaspi переводом. Для клубов Кыргызстана — оплата по договорённости, напишите нам в WhatsApp. Цена за один клуб, все столы и залы включены.</p>${prPromo()}
  <section class="z-sec"><h2 class="z-h">Что входит</h2><div class="z-card tf-f">${F.map(([i,t,d])=>`<div class="i"><i>${i}</i><div><b>${t}</b><span>${d}</span></div></div>`).join('')}</div></section>
  ${S.session?'':`<section class="z-sec"><h2 class="z-h">Как подключиться</h2><div class="tf-st">${steps.map(([t,d],k)=>`<div><i>${k+1}</i><b>${t}</b><span>${d}</span></div>`).join('')}</div></section>`}
  <section class="z-cta"><div><b>Остались вопросы?</b><p>Напишите в WhatsApp — расскажем, как всё устроено.</p></div><a class="z-btn" href="${wa}"${X}>${ZI.wa}Написать в WhatsApp</a></section></div>`};

/* ---------- Вход для клубов ---------- */
const zCabinet0=renderCabinet;
renderCabinet=function(){if(S.admin&&!S.session)return zCabinet0();if(S.session)return zCab();const waT=t=>'https://wa.me/77764308322?text='+encodeURIComponent(t);
  return`<section class="z-band"><div class="au-w"><div class="z-ph"><div class="tx"><h1>Вход для клубов</h1><p class="sub">Клуб создаёт турниры, вносит игроков и ведёт счёт.</p></div></div></div></section><div class="au-w">
  <div class="z-card au-c"><label class="z-f"><span>Почта</span><input class="z-in" id="lg-email" type="email" autocomplete="username"></label><label class="z-f"><span>Пароль</span><input class="z-in" id="lg-pass" type="password" autocomplete="current-password"></label>
  <button class="z-btn" data-act="login">Войти</button><div class="err" id="lg-err"></div>
  ${UI.fg?`<div class="au-fg"><b>Восстановить пароль</b><p>Пришлём на почту клуба ссылку для нового пароля.</p><label class="z-f"><span>Почта клуба</span><input class="z-in" id="fg-email" type="email" autocomplete="username"></label><div class="au-fb"><button class="z-btn" data-act="fgSend">Прислать ссылку</button><button class="z-btn l2" data-act="fgToggle">Отмена</button></div><div class="err" id="fg-err"></div><div class="ok-msg" id="fg-ok"></div><p class="z-hint">Не приходит письмо? <a href="${waT('Здравствуйте! Не могу восстановить пароль от профиля клуба')}" target="_blank" rel="noopener" style="color:var(--blue-i)">Напишите нам в WhatsApp</a></p></div>`:`<button class="au-lk" data-act="fgToggle">Забыли пароль?</button>`}</div>
  <div class="au-n"><b>Ещё нет аккаунта?</b><p>Подключим ваш клуб и выдадим почту и пароль для входа.</p><a class="z-btn" href="${waT('Здравствуйте! Хочу подключить клуб к kazbilliard')}" target="_blank" rel="noopener">${ZI.wa}Подключить клуб в WhatsApp</a><a class="au-lk" href="#price">Сколько стоит — смотреть подписку</a></div></div>`};

/* ---------- Счётчик шаров: настройка (сам счётчик — прежний экран) ---------- */
const zCounter0=renderCounter;
renderCounter=function(){if(CT&&!CT.setup)return zCounter0();const c=CT||{p:['',''],disc:CT_DISC[0],target:100,wins:3};const cont=ctCont(c.disc);
  const f=(l,inp)=>`<label class="z-f"><span>${l}</span>${inp}</label>`;
  return`<section class="z-band"><div class="au-w"><div class="z-ph"><div class="tx"><h1>Счётчик шаров</h1><p class="sub">Для игры у стола. Ничего не нужно регистрировать.</p></div></div></div></section><div class="au-w">
  <div class="z-card au-c"><div class="z-fr">${f('Игрок 1',`<input class="z-in" id="ct-p0" value="${esc(c.p[0])}" placeholder="Имя">`)}${f('Игрок 2',`<input class="z-in" id="ct-p1" value="${esc(c.p[1])}" placeholder="Имя">`)}</div>
  ${f('Дисциплина',`<select class="z-in" id="ct-disc" data-ct="disc">${CT_DISC.map(d=>`<option ${d===c.disc?'selected':''}>${d}</option>`).join('')}</select>`)}
  <div class="z-fr">${cont?f('Партия до шаров',`<input class="z-in" id="ct-target" type="number" inputmode="numeric" min="1" max="999" value="${c.target||100}">`):f('Партия до шаров',`<input class="z-in" id="ct-target" type="number" inputmode="numeric" min="1" max="15" value="${c.fb||8}">`)+f('Матч до побед',`<input class="z-in" id="ct-wins" type="number" inputmode="numeric" min="1" max="25" value="${c.wins||3}">`)}</div>
  <button class="z-btn" data-act="ctStart">Начать</button>${CT&&CT.setup&&CT.s?'<button class="z-btn l2" style="margin-top:8px" data-act="ctBack">Вернуться к игре</button>':''}</div></div>`};

/* ---------- Страница игрока ---------- */
renderPlayer=function(id){const H=pHist(id);const bk=ADM?['#admin/players','Игроки']:backTo('p-'+id);
  if(H.info&&hidP(id))return zBand(zBack(bk[0],bk[1])+`<div class="z-ph"><div class="av${H.info.photo?' im':''}">${pAv(H.info,fio(H.info))}</div><div class="tx"><h1>${esc(fio(H.info))}</h1></div></div>`)+'<div class="z-w"><div class="z-card p zm-e" style="margin-top:20px">Игрок скрыл статистику</div></div>';
  if(!H.info)return zBand(zBack(bk[0],bk[1])+`<div class="z-ph"><div class="tx"><h1>Игрок</h1></div></div>`)+'<div class="z-w"><div class="z-card p zm-e" style="margin-top:20px">Игрок не найден или ещё не играл в опубликованных турнирах.</div></div>';
  const hidN=HIDP.has(id)?'<div class="z-w"><p class="z-foot" style="margin:16px 0 0">Статистика скрыта. Эту страницу с цифрами видите только вы.</p></div>':'';
  const p=H.info,nm=fio(p),n=H.ms.length,w=H.ms.filter(x=>x.win).length,fin=H.ts.filter(x=>x.pl&&!x.qual);
  const med=[1,2,3].map(k=>fin.filter(x=>x.pl.from===k&&(k===3||x.pl.to===k)).length);const bp=fin.length?fin.reduce((a,x)=>!a||x.pl.from<a.from||(x.pl.from===a.from&&x.pl.to<a.to)?x.pl:a,null):null;const best=bp?(bp.from===bp.to?bp.from:bp.from+'–'+bp.to):0;
  const meta=[p.city?`<span>${ZI.pin}${esc(p.city)}</span>`:'',p.club?`<span>клуб ${esc(p.club)}</span>`:'',p.rank&&p.rank!=='б/р'?`<span>${esc(p.rank)}</span>`:'',byear(p)?`<span>${byear(p)} г.р.</span>`:''].join('');
  const tile=(v,l,a)=>`<div class="z-tile${a?' a':''}"><b>${v}</b><span>${l}</span></div>`;
  const tiles=`<div class="z-tiles pl-t">${tile(H.ts.length,plW(H.ts.length,['турнир','турнира','турниров']))}${tile(n,plW(n,['матч','матча','матчей']))}${tile(n?Math.round(w*100/n)+'%':'—','побед')}${tile(best?best+' место':'—','лучший результат',best&&bp.from<=3)}</div>`;
  const chip=x=>x.qual&&x.pl&&x.pl.from===1?'<em class="z-chip ok">Вышел из отбора</em>':x.pl?`<em class="z-chip${x.pl.from<=3?' warn':''}">${x.pl.from<=3?ZI.trophy:''}${x.pl.from===x.pl.to?x.pl.from:x.pl.from+'–'+x.pl.to} место</em>`:x.st==='live'?'<em class="z-chip lv"><i></i>Играет</em>':x.st==='play'?'<em class="z-chip ok">В игре</em>':'<em class="z-chip">Выбыл</em>';
  const trs=H.ts.map(x=>{const c=club(x.T.clubId)||{};return`<a class="z-lr pl-tr" href="#t-${x.T.id}"><span class="d"><b>${esc(x.T.date?fdate(x.T.date).replace(' '+zYr(),''):'')}</b></span><span class="t"><b>${esc(x.T.title)}</b><small>${esc([c.name,x.T.city].filter(Boolean).join(' · '))}</small></span><span class="w">${x.w+x.l?`${x.w}–${x.l}`:''}</span><span class="zx">${chip(x)}</span></a>`}).join('');
  const OP={};H.ms.forEach(x=>{if(hidP(x.opp))return;const o=OP[x.opp]||(OP[x.opp]={id:x.opp,name:x.oppName,photo:'',w:0,l:0});if(x.oppPh&&!o.photo)o.photo=x.oppPh;x.win?o.w++:o.l++});
  const ops=Object.values(OP).sort((a,b)=>(b.w+b.l)-(a.w+a.l)||b.w-a.w).slice(0,5).map(o=>`<a class="z-lr pl-op" href="#p-${o.id}"><i class="z-av${o.photo?' im':''}">${pAv(o,o.name)}</i><span class="t"><b>${esc(o.name)}</b><small>${o.w+o.l} ${plW(o.w+o.l,['встреча','встречи','встреч'])}</small></span><span class="s${o.w>o.l?'':o.w<o.l?' lo':' eq'}">${o.w}:${o.l}</span></a>`).join('');
  const form=H.ms.slice(0,10).map(x=>`<i class="${x.win?'w':'l'}" title="${esc((x.win?'Победа ':'Поражение ')+x.me+':'+x.op+(hidP(x.opp)?'':' — '+x.oppName))}">${x.win?'В':'П'}</i>`).join('');
  const A=pAch(H);const pr=a=>{const m=/(\d+) из (\d+)/.exec(a[4]||'');return m?[+m[1],+m[2]]:null};const k=A.filter(a=>a[3]).length,pc=A.length?Math.round(k*100/A.length):0;
  const on=A.filter(a=>a[3]),go=A.filter(a=>!a[3]&&pr(a)&&pr(a)[0]>0).sort((a,b)=>pr(b)[0]/pr(b)[1]-pr(a)[0]/pr(a)[1]),rest=A.filter(a=>!a[3]&&!go.includes(a));
  const ach=a=>{const q=!a[3]&&pr(a);return`<div class="pl-a${a[3]?' on':''}"><i>${ACH_I[a[0]]}</i><div><b>${a[1]}</b><small>${a[2]}</small>${q?`<span class="pl-pb"><u style="width:${Math.max(4,Math.round(q[0]*100/q[1]))}%"></u></span>`:''}</div>${q?`<em>${q[0]} из ${q[1]}</em>`:''}</div>`};
  return zBand(zBack(bk[0],bk[1])+`<div class="z-ph"><div class="av${p.photo?' im':''}">${pAv(p,nm)}</div><div class="tx"><h1>${esc(nm)}</h1>${meta?`<div class="z-meta">${meta}</div>`:''}</div><div class="ac"><button class="z-btn g" data-act="shareP" data-id="${esc(id)}">${ZI.share}Поделиться</button></div></div>${tiles}`)+hidN+
  `<div class="z-w z-cols pl-g"><div>${H.up.length?`<section><h2 class="z-h">Ближайшие турниры <span>${H.up.length}</span></h2><div class="z-card">${H.up.map(T=>{const c=club(T.clubId)||{};return`<a class="z-lr pl-tr" href="#t-${T.id}"><span class="d"><b>${esc(T.date?fdate(T.date).replace(' '+zYr(),''):'')}</b></span><span class="t"><b>${esc(T.title)}</b><small>${esc([c.name,T.city].filter(Boolean).join(' · '))}</small></span><span class="w"></span><span class="zx"><em class="z-chip ok">Записан</em></span></a>`}).join('')}</div></section>`:''}<section><h2 class="z-h">Турниры <span>${H.ts.length}</span></h2><div class="z-card">${H.ts.length?`<div class="z-lh pl-tr"><span>Дата</span><span>Турнир</span><span>Матчи</span><span style="justify-self:end">Результат</span></div>${trs}`:'<div class="zm-e" style="padding:20px">Пока не сыграл ни одного турнира на kazbilliard.</div>'}</div></section>
  ${ops?`<section><h2 class="z-h">Соперники <span>чаще всего</span></h2><div class="z-card">${ops}</div><p class="z-foot">Статистика только по турнирам, сыгранным на kazbilliard.com</p></section>`:''}</div>
  <div>${form?`<section><h2 class="z-h">Последние матчи</h2><div class="z-card p"><div class="pl-fm">${form}</div><p class="z-foot">В — победа, П — поражение. Слева — самый свежий</p></div></section>`:''}
  ${med.some(Boolean)?`<section><h2 class="z-h">Призовые места</h2><div class="z-card p"><div class="pl-md">${med.map((m,i)=>`<div class="${m?'on':''}"><b>${m||'—'}</b><span>${i+1} место</span></div>`).join('')}</div></div></section>`:''}</div></div>
  ${A.length?`<div class="z-w"><section class="z-sec"><h2 class="z-h">Достижения <span>${k} из ${A.length}</span><span class="r pl-at"><span class="pl-pb"><u style="width:${pc}%"></u></span><b>${pc}%</b></span></h2><div class="z-card p pl-ac">${[...on,...go,...rest].map(ach).join('')}</div></section></div>`:''}`};

/* ---------- Страница турнира: синяя шапка + вкладки; содержимое вкладок ниже ---------- */
const zT0=renderT;
renderT=function(T){const html=zT0(T);const b=CUR.b;const d=document.createElement('div');d.innerHTML=html;const q=s=>d.querySelector(s);
  const st=tStatus(T,b),c=club(T.clubId),own=isOwner(T);const tb=q('.tband');if(!tb)return html;
  const tab=(q('.tabs button.on')||{dataset:{}}).dataset.tab||'';const wide=tab==='grid'&&(T.format==='de'||T.format==='se'); /* сетка — во всю ширину окна, как на основном сайте */
  /* действия справа сверху */
  const act=q('.th-act');let acts='';if(act){act.querySelectorAll('.th-ed').forEach(x=>x.className='z-btn g s th-ed');act.querySelectorAll('.dots').forEach(x=>{x.className='z-btn g s sq zdots';x.innerHTML=ZI.more});
    act.querySelectorAll('.btn.red').forEach(x=>x.className='z-btn s zred');act.querySelectorAll('.btn.ghost').forEach(x=>x.className='z-btn g s');acts=act.innerHTML}
  const bk=T.parent?['#t-'+T.parent,'Все этапы']:T.match?['#home','На главную']:backTo('t-'+T.id);
  /* признаки */
  const chips=[`<em class="z-chip${st==='done'?'':' w'}${st==='live'?' lv':''}"><i></i>${T.match&&st==='done'?'Завершена':ST_LABEL[st]}</em>`,T.match?'<em class="z-chip">Встреча</em>':'',T.pair?'<em class="z-chip">Парный</em>':'',T.category&&T.category!=='Клубный'?`<em class="z-chip">${esc(T.category)}</em>`:'',isPub(T)||own?'':'<em class="z-chip">черновик</em>'].join('');
  const rt=[...d.querySelectorAll('.th-rt')].map(x=>x.outerHTML).join('');
  const date=liveSince(T)?'Идёт '+liveSince(T).since:fdates(T)+(T.time?' · '+esc(T.time):'');
  const ql=(u=>{u.innerHTML=qLinksLi(T)||'';u.querySelectorAll('span').forEach(x=>{const e=document.createElement('i');e.className='zqt';e.innerHTML=x.innerHTML;x.replaceWith(e)});return[...u.children].map(li=>`<span class="zql">${li.innerHTML}</span>`).join('')})(document.createElement('ul'));
  const pl=isOrg(c)?(v=>`<span>${ZI.pin}${esc(T.city||'')}${v?(T.city?', ':'')+(v.id?`<a href="#c-${v.id}">${esc(v.name)}</a>`:esc(v.name)):''}</span><span>${ZI.users}Организатор — <a href="#c-${c.id}">${esc(c.name)}</a></span>`)(tVen(T)):c.name?`<span>${ZI.pin}${c.id?`<a href="#c-${c.id}">${esc(c.name)}</a>`:esc(c.name)}${ptOf(T)&&tAddr(T)?`<a href="${gisLink({city:c.city,address:tAddr(T)})}" target="_blank" rel="noopener">${esc(tAddr(T))}</a>`:''}</span>`:'';
  const meta=`<span>${ZI.cal}${date}</span>${pl}${T.match||T.status==='reg'?'':`<span>${ZI.net}${esc(tFmt(T,b))}</span>`}${ql}<span>${ZI.target}${esc(T.discipline||'')}${T.pair?' · парный':''}${T.match?' · до '+raceW(T,T.raceTo):''}</span>`;
  /* победитель и ход турнира */
  const champ=b.finished&&!b.stop&&b.places&&b.places[0]&&b.places[0].ids[0]?pname(T,P(b.places[0].ids[0])):'';
  const win=b.stop&&b.finished?`<div class="tb-win q"><div><small>Вышли в олимпийку</small><b>${stQuals(T).map(p=>esc(surname(fio(p)))).join(', ')}</b></div></div>`:champ?`<div class="tb-win"><i>${ZI.trophy}</i><div><small>Победитель</small><b>${esc(champ)}</b></div></div>`:'';
  const done=b.all.filter(m=>m.state==='done').length,tot=b.all.filter(m=>m.state!=='bye').length,lvN=b.all.filter(m=>m.state==='live').length,n=T.players.length;
  const pw=T.pair?pairW(n).replace(/^\d+ /,''):plW(n,['игрок','игрока','игроков']);
  const prog=!T.match&&!T.stages&&T.status!=='reg'&&tot?`<div class="tb-st"><span><b>${done}</b> сыграно из ${tot}</span>${b.finished||!lvN?'':`<span><b>${lvN}</b> играют сейчас</span>`}<span><b>${n}</b> ${pw}</span></div>`:'';
  /* кнопки под названием: запись, трансляция */
  const lk=q('.th-links');let links='';if(lk){lk.querySelectorAll('.th-reg').forEach(x=>x.className='z-btn th-reg');lk.querySelectorAll('.tv').forEach(x=>x.className='z-btn g tv');links=`<div class="tb-lk">${lk.innerHTML}</div>`}
  const dr=q('.th-draft');const draft=dr&&dr.matches('.th-noph')?`<div class="z-note" style="margin-top:20px">${ZI.eye}<span>Не указан телефон — игроки не могут записаться</span><button class="z-btn s" data-act="phAsk">Указать телефон</button></div>`:dr?`<div class="z-note" style="margin-top:20px">${ZI.eye}<span>Черновик — виден только вам</span><button class="z-btn s" data-act="pubT">Опубликовать</button></div>`:'';
  /* вкладки */
  const tbs=[...d.querySelectorAll('.tabs button')];const tabs=tbs.length>1?`<div class="z-tabs tb-tabs">${tbs.map(x=>{const cn=x.querySelector('.cnt');const t=cn?x.textContent.slice(0,-cn.textContent.length):x.textContent;return`<button class="${x.className}" data-act="tab" data-id="${T.id}" data-tab="${x.dataset.tab}">${esc(t)}${cn?`<em>${esc(cn.textContent)}</em>`:''}</button>`}).join('')}</div>`:'';
  tb.remove();
  /* участники: без пустых столбцов и без столбца «Клуб»; «Страна» скрыта, только если она у всех одна */
  d.querySelectorAll('.pl-p table.tb').forEach(t=>{const ths=[...t.querySelectorAll('thead th')],rows=[...t.querySelectorAll('tbody tr')];if(!rows.length||rows.some(r=>r.children.length!==ths.length))return;
    const kill=ths.map((th,i)=>{const nm=th.textContent.trim().toLowerCase();return nm==='клуб'||(nm==='страна'&&new Set(rows.map(r=>r.children[i].textContent.trim())).size<2)||(i>1&&nm&&rows.every(r=>!r.children[i].textContent.trim()&&!r.children[i].querySelector('button,input,select,svg,img')))});
    kill.forEach((k,i)=>{if(k){ths[i].remove();rows.forEach(r=>r.children[i].dataset.zk='1')}});rows.forEach(r=>[...r.querySelectorAll('[data-zk]')].forEach(x=>x.remove()))});
  /* подготовка: блок «Новый участник» — сверху во всю ширину, список под ним */
  d.querySelectorAll('.two').forEach(x=>{if(x.querySelector('.np-p'))x.classList.add('np-top')});
  const band=`<section class="z-band tb-b"><div class="z-w${wide?' wide':''}"><div class="tb-top">${zBack(bk[0],bk[1])}<div class="tb-ac">${acts}</div></div>
  <div class="tb-g"><div><div class="tb-ch">${chips}</div><h1>${esc(T.title)}</h1>${rt}<div class="z-meta">${meta}</div>${links}</div>${win||prog?`<div>${win}${prog}</div>`:''}</div></div></section>${tabs?`<div class="z-w${wide?' wide':''} tb-tw">${tabs}</div>`:''}`; /* вкладки — белой полосой под шапкой */
  return band+`<div class="z-w${wide?' wide':''} tb-w tb-${tab||'x'}">${draft}${d.innerHTML}</div>`};
{const f0=tabsIntoView;tabsIntoView=function(){f0();const w=document.querySelector('.z-tabs'),a=w&&w.querySelector('.on');if(w&&a)w.scrollLeft=Math.max(0,a.offsetLeft+a.offsetWidth-w.clientWidth+16)}}

/* Итоги */
const zResult0=renderResult;
renderResult=function(T,b){if(!b.finished){const h=zResult0(T,b);return /class="empty"/.test(h)?`<div class="z-card p zm-e" style="margin-top:20px;text-align:center">${h.replace(/^<div class="empty">|<\/div>$/g,'')}</div>`:`<div style="margin-top:20px">${h}</div>`}
  const own=isOwner(T);
  const cbar=own?(T.closed?`<div class="z-note b" style="margin-top:20px">${ZI.lock}<span>${b.halt?`<b>Турнир остановлен</b> — сыграно ${b.all.filter(m=>m.state==='done').length} из ${b.all.length}, места по таблице.`:'<b>Турнир закрыт</b> — итоги окончательные, правки отключены.'}</span><button class="z-btn s" data-act="reopenT">Открыть для правок</button></div>`:`<div class="z-note b" style="margin-top:20px">${ZI.check}<span><b>Все матчи сыграны.</b> Проверьте итоги и закройте турнир — после этого результаты нельзя будет случайно изменить.</span><button class="z-btn s" data-act="closeAsk">Закрыть турнир</button></div>`):'';
  const qs=tQualsOf(T);const qsh=qShort(qs);const plN={},qOf={};b.places.forEach(pl=>pl.ids.forEach(id=>{plN[id]=pl.from}));
  qs.forEach((x,i)=>stQuals(x.q).forEach(p=>{if(!qOf[p.id])qOf[p.id]=qsh[i]}));
  const places=b.places.filter(p=>p.from<=8).map((p,i)=>`<div class="rs-p${p.from===1?' first':''}"><span class="rs-n${p.from<=3?' g'+p.from:''}">${p.from===1?ZI.trophy:''}${p.from===p.to?p.from:p.from+'–'+p.to}</span><div class="rs-l">${p.ids.map(id=>`<a href="#p-${id}">${esc(pname(T,P(id)))}${qs.length&&qOf[id]?`<small>${esc(qOf[id])}</small>`:''}</a>`).join('')}${p.label?`<small>${p.label}</small>`:''}</div></div>`).join('');
  const tools=own?`<span class="r rs-t"><button data-act="shareRes">${ZI.share}Поделиться</button><button data-act="printPlaces">${ZI.print}Печать</button><button data-act="xlsT">${ZI.xls}Excel</button></span>`:'';
  const qPan=qs.length?`<section><h2 class="z-h">Отборы <span>${zPl(qs.length,['отбор','отбора','отборов'])} · ${qs.every(x=>x.n===qs[0].n)?(qs.length>1?'вышли по ':'вышли ')+qs[0].n:'вышли '+qs.map(x=>x.n).join(' и ')}</span></h2><div class="z-card">${qs.map(x=>{const q=x.q,ids=new Set(T.players.map(p=>p.id));const ws=stQuals(q).filter(p=>ids.has(p.id)).sort((a,c)=>(plN[a.id]||99)-(plN[c.id]||99));const np=(q.players||[]).length;
    return`<div class="rs-q"><b><a href="#t-${q.id}">${esc(q.title)}</a></b><small>${esc([q.date?fdate(q.date):'',zPl(np,['игрок','игрока','игроков'])].filter(Boolean).join(' · '))}</small><p><span>Вышли:</span> ${ws.map(p=>`<a href="#p-${p.id}">${esc(surname(fio(p)))}</a>`).join(', ')}</p><a class="z-lk" href="#t-${q.id}">Сетка отбора${ZI.chev}</a></div>`}).join('')}</div></section>`:'';
  return`${cbar}<div class="${qPan?'z-cols rs-g':'rs-1'}"><section><h2 class="z-h">Итоговые места${tools}</h2><div class="z-card">${places}</div></section>${qPan}</div>`};

/* Ведомость */
const zSheet0=renderSheet;
renderSheet=function(T,b){const st=stageMap(b);const ms=b.all.filter(m=>m.state!=='bye').sort((x,y)=>x.no-y.no);const c=club(T.clubId);
  const nm=s=>s.t==='p'?esc(pname(T,s))+vfS(T,s):'';
  const rows=ms.map(m=>{const r=m.res,dn=m.state==='done',w=s=>dn&&m.winner.t==='p'&&m.winner.id===s.id;
    const sc=r&&r.tp&&dn?'ТП':r&&(dn||m.state==='live')?r.sa+':'+r.sb:m.state==='ready'?'ждут':'';
    return`<div class="z-lr sh-r ${m.state}" data-act="match" data-mid="${m.id}"><span class="no">${m.no}</span><span class="sg">${esc(st[m.id]||'')}</span><span class="tbn">${r&&r.table?r.table:''}</span><span class="mt">№${m.no}${st[m.id]?' · '+esc(st[m.id]):''}${r&&r.table?' · стол '+r.table:''}</span><span class="a${w(m.a)?' wn':''}">${nm(m.a)}</span><span class="sc"${r&&r.tp&&dn?` title="Техническое поражение${r.tp==='both'?' обоим':''} · ${esc(TPR[r.reason||'no'])}"`:''}>${sc}</span><span class="b${w(m.b)?' wn':''}">${nm(m.b)}</span></div>`}).join('');
  return`<section class="z-sec zs-scr"><h2 class="z-h">Ведомость <span>сыграно ${ms.filter(m=>m.state==='done').length} из ${ms.length}</span>${isOwner(T)?`<span class="r rs-t"><button data-act="print">${ZI.print}Печать</button></span>`:''}</h2><div class="z-card"><div class="z-lh sh-r"><span>№</span><span>Стадия</span><span>Стол</span><span>Игрок</span><span>Счёт</span><span>Игрок</span></div>${rows}</div></section><div class="z-print">${zSheet0(T,b)}</div>`};

/* ---------- Кабинет клуба: шапка с вкладками, содержимое разделов — прежние блоки в новом оформлении ---------- */
function zCab(){const html=zCabinet0();const d=document.createElement('div');d.innerHTML=html;const q=x=>d.querySelector(x);const c=club(S.session);
  const body=q('.cb-body');if(!body)return html;
  const tabs=[...d.querySelectorAll('.cb-nav a')].map(a=>{const sp=a.querySelector('span'),em=a.querySelector('em');return`<button class="${a.classList.contains('on')?'on':''}" data-act="cbGo" data-to="${esc(a.dataset.to||'')}">${esc(sp?sp.textContent:a.textContent)}${em&&em.textContent.trim()?`<em>${esc(em.textContent)}</em>`:''}</button>`}).join('');
  zCabFix(body);/* один разбор разметки на всё */
  const tip=q('.pw-tip')?`<div class="z-note" style="margin-top:20px">${ZI.key}<span>Советуем сменить пароль, который вам выдали.</span><button class="z-btn s" data-act="pwOpen">Сменить пароль</button></div>`:whOld(c)?`<div class="z-note b" style="margin-top:20px">${WHI}<span>Цены на странице клуба обновлены ${fdate(whAt(c))}. Они всё ещё верные?</span><button class="z-btn s" data-act="whOk">Да, верные</button><button class="z-btn s" data-act="cbGo" data-to="h">Изменить</button></div>`:'';
  const sub=[...d.querySelectorAll('.csub')].map(x=>x.outerHTML).join('');
  return`<section class="z-band tabbed"><div class="z-w"><div class="z-ph"><div class="av${c.logo?' im':''}">${avHTML(c)}</div><div class="tx"><h1>${esc(c.name)}</h1><div class="z-meta"><span>${isOrg(c)?'Кабинет организатора':'Кабинет клуба'}</span><span><a href="#c-${esc(c.id)}">${isOrg(c)?'Моя страница':'Страница клуба'}</a></span></div></div>${UI.cabTab&&UI.cabTab!=='t'||S.tournaments.some(t=>t.clubId===c.id)?`<div class="ac"><button class="z-btn" data-act="newT">${ZI.plus}Новый турнир</button></div>`:''}</div>
  <div class="z-tabs">${tabs}</div></div></section><div class="z-w tb-w cb-w">${tip}${sub}${body.innerHTML}</div>`}
cabRows=function(list){const o={live:0,reg:1,done:2};return list.map(T=>{const b=T.status==='reg'?null:build(T);return{T,b,st:T.status==='reg'?'reg':b.finished?'done':'live'}})
  .sort((x,y)=>o[x.st]-o[y.st]||((x.st==='done'?-1:1)*(x.T.date||'').localeCompare(y.T.date||'')))
  .map(({T,b,st})=>zTRow(T,b,st==='live'?'live':st==='reg'?'soon':'done',{cls:'cb-r',go:1,tag:!isPub(T)?'Черновик':st==='reg'?'Подготовка':''})).join('')};
function zCabFix(w){
  w.querySelectorAll('.cb-sec').forEach(x=>{if(x.querySelectorAll(':scope>.cb-b').length>1)x.classList.add('cb-2c')});
  w.querySelectorAll('.xseg').forEach(x=>x.remove());
  w.querySelectorAll('.kc-h').forEach(k=>{k.querySelectorAll('h2,[data-act=newT]').forEach(x=>x.remove());if(!k.children.length)k.remove()});
  /* турниры: заголовок с фильтром и таблица */
  w.querySelectorAll('.hlist.cbl').forEach(l=>{const bx=l.parentElement,h3=bx.querySelector(':scope>h3'),seg=bx.querySelector(':scope>.cb-seg');
    const hd=document.createElement('div');hd.className='cb-hd';const n=h3&&h3.querySelector('em')?h3.querySelector('em').textContent.replace(/[()]/g,''):'';
    hd.innerHTML=`<h2 class="z-h">Турниры клуба <span>${esc(n)}</span></h2>`;if(seg){seg.className='z-seg';hd.appendChild(seg)}if(h3)h3.remove();bx.insertBefore(hd,l);
    l.className='z-card';l.insertAdjacentHTML('afterbegin',`<div class="z-lh cb-r"><span>Дата</span><span>Турнир</span><span>Игроки</span><span>Статус</span><span></span></div>`)});
  /* о клубе: контакты и соцсети — две карточки */
  w.querySelectorAll('.panel').forEach(p=>{const kv=p.querySelector(':scope>.cb-kv');if(!p.querySelector(':scope>.cb-id')||!kv)return;const ch=[...kv.children];const i=ch.findIndex(x=>x.tagName==='SPAN'&&/instagram/i.test(x.textContent));if(i<1)return;
    const p2=document.createElement('div');p2.className='panel';p2.innerHTML='<h4 class="cq-h">Соцсети</h4><div class="cb-kv"></div>';ch.slice(i).forEach(x=>p2.firstChild.nextSibling.appendChild(x));
    const g=document.createElement('div');g.className='z-cols cb-2 cb-i';p.replaceWith(g);g.appendChild(p);g.appendChild(p2)});
}

/* ---------- Новый турнир: синяя шапка, сама форма прежняя ---------- */
{const f0=renderCreate;renderCreate=function(){const d=document.createElement('div');d.innerHTML=f0();const w=d.querySelector('.wz'),hd=d.querySelector('.wz-head');if(!w||!hd)return d.innerHTML;
  const h1=hd.querySelector('h1'),p=hd.querySelector('p');const t=h1?h1.textContent:'Новый турнир',sub=p?p.textContent:'';hd.remove();
  return`<section class="z-band"><div class="nt5">${zBack('#cabinet','Кабинет клуба')}<div class="z-ph"><div class="tx"><h1>${esc(t)}</h1>${sub?`<p class="sub">${esc(sub)}</p>`:''}</div></div></div></section><div class="nt5 tb-w nt-w">${d.innerHTML}</div>`}}

/* Страховка: если новый экран упал с ошибкой — не оставляем пустую страницу: показываем прежний экран, а где его уже нет — короткое сообщение */
Z_NAMES.forEach(n=>{const nw=window[n],od=Z_OLD[n];if(typeof nw!=='function'||nw===od)return;
  window[n]=function(){try{return nw.apply(this,arguments)}catch(e){console.error('z-ui',n,e);window.__zErr=(window.__zErr||0)+1;
    if(typeof od==='function'){if(n!=='cabRows'&&n!=='renderResult'&&n!=='renderSheet')document.body.classList.remove('z');return od.apply(this,arguments)}
    return n==='cabRows'?'':'<div class="z-w"><div class="z-card p zm-e" style="margin-top:24px">Не удалось показать страницу. Обновите её. Если не поможет — напишите нам в WhatsApp +7 776 430 83 22.</div></div>'}}});
