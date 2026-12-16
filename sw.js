// Com internet: sempre busca a versão nova. Sem internet: usa a cópia guardada.
var CACHE='pinta-vania-v1';
var ARQUIVOS=["./", "index.html", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png", "fonts/f0.woff2", "fonts/f1.woff2", "fonts/f2.woff2", "fonts/f3.woff2", "arte/chale.jpg", "arte/jardim_flor.jpg", "arte/noite_neve.jpg", "arte/cesta_flores.jpg", "arte/arvore_natal.jpg", "arte/fogos.jpg", "arte/rosas_vaso.jpg", "arte/cerejeira.jpg", "arte/arranjo.jpg", "arte/rua_neve.jpg", "arte/tulipa.jpg", "arte/vila_mar.jpg", "arte/porto_neve.jpg", "arte/colheita.jpg", "arte/lilases.jpg", "arte/girassois.jpg", "arte/peonias.jpg", "arte/amendoeira.jpg", "arte/inverno.jpg", "arte/ponte_japonesa.jpg", "arte/jardim_monet.jpg", "arte/allingham.jpg"];
self.addEventListener('install',function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){
    return c.addAll(ARQUIVOS.map(function(u){return new Request(u,{cache:'reload'})}));
  }).then(function(){return self.skipWaiting()}));
});
self.addEventListener('activate',function(e){
  e.waitUntil(caches.keys().then(function(ks){
    return Promise.all(ks.filter(function(k){return k.indexOf('pinta-vania-')===0&&k!==CACHE}).map(function(k){return caches.delete(k)}));
  }).then(function(){return self.clients.claim()}));
});
self.addEventListener('fetch',function(e){
  var req=e.request;
  if(req.method!=='GET'||new URL(req.url).origin!==location.origin)return;
  e.respondWith(caches.open(CACHE).then(function(c){
    var guardado=function(){return c.match(req,{ignoreSearch:true}).then(function(r){return r||(req.mode==='navigate'?c.match('./'):undefined)})};
    var rede=fetch(req.url,{cache:'no-cache'}).then(function(r){
      if(r.ok)c.put(req,r.clone());
      return r;
    });
    var espera=new Promise(function(ok){setTimeout(ok,3000)}).then(guardado);
    return Promise.race([rede,espera.then(function(r){return r||rede})]).catch(guardado);
  }));
});
