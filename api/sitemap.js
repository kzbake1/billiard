const SB='https://dhsrklircobualygdacz.supabase.co',KEY='sb_publishable_CoPq83PXPQWtfTzMECB7jg_VI-tjPyM';
async function get(path){const r=await fetch(SB+'/rest/v1/'+path,{headers:{apikey:KEY,Authorization:'Bearer '+KEY}});if(!r.ok)return[];return r.json()}
module.exports=async(req,res)=>{
  const B='https://kazbilliard.com';const u=[[B+'/','daily'],[B+'/clubs','weekly'],[B+'/coaches','weekly'],[B+'/rating','weekly'],[B+'/calendar','weekly']];
  try{const [cl,co,ts]=await Promise.all([get('club?select=id,name,is_test&deleted_at=is.null'),get('coach?select=id&deleted_at=is.null&hidden=is.false'),
      get('tournament?select=id,club_id,pub:data->pub,parent:data->parent,date:data->>date&deleted_at=is.null&limit=5000')]);
    const test=new Set(cl.filter(c=>c.is_test).map(c=>c.id));
    cl.filter(c=>c.name&&!c.is_test&&/^[a-z0-9-]+$/.test(c.id)).forEach(c=>u.push([B+'/club/'+c.id,'weekly']));
    co.filter(c=>/^[a-z0-9]+$/.test(c.id)).forEach(c=>u.push([B+'/coach/'+c.id,'weekly']));
    ts.filter(t=>t.pub!==false&&!t.parent&&!test.has(t.club_id)&&/^[a-z0-9]+$/.test(t.id)).forEach(t=>u.push([B+'/t/'+t.id,'daily',/^\d{4}-\d{2}-\d{2}$/.test(t.date||'')?t.date:'']));
  }catch(e){}
  const xml='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+u.map(([l,f])=>'<url><loc>'+l+'</loc><changefreq>'+f+'</changefreq></url>').join('\n')+'\n</urlset>\n';
  res.setHeader('Content-Type','application/xml; charset=utf-8');res.setHeader('Cache-Control','public, s-maxage=600, stale-while-revalidate=600');res.status(200).send(xml)};
