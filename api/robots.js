module.exports=(req,res)=>{const h=String(req.headers&&req.headers.host||'');const prod=/^(www\.)?kazbilliard\.com$/.test(h);
  res.setHeader('Content-Type','text/plain; charset=utf-8');res.setHeader('Cache-Control','public, s-maxage=600');
  res.status(200).send(prod?'User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: https://kazbilliard.com/sitemap.xml\n':'User-agent: *\nDisallow: /\n')};
