const SB='https://dhsrklircobualygdacz.supabase.co',KEY='sb_publishable_CoPq83PXPQWtfTzMECB7jg_VI-tjPyM';
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pl=(n,a,b,c)=>{const m=n%10,h=n%100;return m===1&&h!==11?a:m>=2&&m<=4&&(h<10||h>=20)?b:c};
async function get(path){const r=await fetch(SB+'/rest/v1/'+path,{headers:{apikey:KEY,Authorization:'Bearer '+KEY}});if(!r.ok)return[];return r.json()}
const LIST={clubs:['Бильярдные клубы Казахстана','Бильярдные клубы Казахстана: адреса, телефоны, столы и ближайшие турниры.'],
 coaches:['Тренеры по бильярду в Казахстане','Тренеры по бильярду в Казахстане: звания, стоимость занятий, воспитанники и контакты.'],
 rating:['Рейтинг игроков в бильярд — Казахстан','Рейтинг игроков Казахстана по результатам рейтинговых турниров на kazbilliard.']};
module.exports=async(req,res)=>{
  const k=String((req.query&&req.query.k)||'');const id=String((req.query&&req.query.id)||'').replace(/[^a-z0-9-]/g,'').slice(0,40);
  let title='',desc='',pth='/',found=true;
  try{
    if(LIST[k]){[title,desc]=LIST[k];pth='/'+k}
    else if(k==='club'&&id){pth='/club/'+id;const [c]=await get('club?select=name,city,address,tables,is_test&deleted_at=is.null&id=eq.'+encodeURIComponent(id));
      if(c&&c.name&&!c.is_test){title=c.name+' — бильярдный клуб'+(c.city?', '+c.city:'');
        desc=['Бильярдный клуб '+c.name,[c.city,c.address].filter(Boolean).join(', '),c.tables?c.tables+' '+pl(+c.tables,'стол','стола','столов'):'','турниры и контакты'].filter(Boolean).join(' · ')}else found=false}
    else if(k==='coach'&&id){pth='/coach/'+id;const [c]=await get('coach?select=data&deleted_at=is.null&hidden=is.false&id=eq.'+encodeURIComponent(id));
      if(c&&c.data&&c.data.name){const d=c.data;title=d.name+' — тренер по бильярду'+(d.city?', '+d.city:'');
        desc=[d.name+' — тренер по бильярду',d.rank&&d.rank!=='б/р'?d.rank:'',d.city,'стоимость занятий, воспитанники и контакты'].filter(Boolean).join(' · ')}else found=false}
  }catch(e){}
  const fs=require('fs'),path=require('path');let page=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
  if(title){const T=esc(title),D=esc(desc),url='https://kazbilliard.com'+pth;
    page=page.replace(/<title>[^<]*<\/title>/,'<title>'+T+' — kazbilliard</title>')
      .replace(/<meta name="description" content="[^"]*">/g,'<meta name="description" content="'+D+'">')
      .replace(/<meta property="og:title" content="[^"]*">/g,'<meta property="og:title" content="'+T+'">')
      .replace(/<meta property="og:description" content="[^"]*">/g,'<meta property="og:description" content="'+D+'">')
      .replace(/<link rel="canonical" id="canon" href="[^"]*">/,'<link rel="canonical" id="canon" href="'+url+'">')
      .replace('<meta property="og:type" content="website">','<meta property="og:type" content="website"><meta property="og:url" content="'+url+'">')}
  res.setHeader('Content-Type','text/html; charset=utf-8');
  res.setHeader('Cache-Control','public, s-maxage=60, stale-while-revalidate=60');
  res.status(found?200:404).send(page)};
