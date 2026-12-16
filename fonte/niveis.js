/* ---------- níveis sem fim: cada nível é desenhado na hora, sempre igual para o mesmo número ---------- */
/* índice salvo do nível n = BASE+n-1. NÃO mudar as contas daqui para níveis já jogados: a pintura dela depende delas. */
var BASE=1000;
var CORES=/*CORES*/{};
var NIVEL=(function(){
  var S,rnd;
  function sorte(seed){return function(){seed=seed+0x6D2B79F5|0;var t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
  function um(a){return a[rnd()*a.length|0]}
  function duas(a){var x=um(a),y;do y=um(a);while(y===x);return [x,y]}
  function P(c,p){S.push([c,p.map(function(q){return [Math.round(q[0]),Math.round(q[1])]})])}
  function R(c,x,y,w,h){P(c,[[x,y],[x+w,y],[x+w,y+h],[x,y+h]])}
  function E(c,cx,cy,rx,ry,rot,n){
    ry=ry===undefined?rx:ry;var a=(rot||0)*Math.PI/180,p=[];n=n||24;
    for(var i=0;i<n;i++){var t=2*Math.PI*i/n,x=rx*Math.cos(t),y=ry*Math.sin(t);p.push([cx+x*Math.cos(a)-y*Math.sin(a),cy+x*Math.sin(a)+y*Math.cos(a)])}
    P(c,p);
  }
  function estrela(c,cx,cy,r,pontas,dentro,giro){
    var p=[],n=(pontas||5)*2;
    for(var i=0;i<n;i++){var a=2*Math.PI*i/n-Math.PI/2+(giro||0),q=i%2?r*(dentro||.46):r;p.push([cx+Math.cos(a)*q,cy+Math.sin(a)*q])}
    P(c,p);
  }
  function faixa(c,y0,amp,per,fase){
    var p=[];for(var x=-20;x<=1040;x+=25)p.push([x,y0+amp*Math.sin(x/per+fase)]);
    p.push([1020,1420],[-20,1420]);P(c,p);
  }
  function fundo(cores,de,ate){
    R(cores[0],-20,-20,1040,1440);
    for(var i=1;i<cores.length;i++)faixa(cores[i],de+(ate-de)*(i-1)/(cores.length-1),28,90+i*35,rnd()*6);
  }

  /* ----- peças: (x, y, tamanho, nível de detalhe 0 a 2) ----- */
  var VIVAS=['vermelho','laranja','ouro','rosa','roxo','azul','turquesa','verde'];
  function flor(x,y,r,d){
    var c=duas(VIVAS),n=5+(rnd()*3|0),i,a;
    E('verde_escuro',x-r*.6,y+r*.75,r*.55,r*.22,35);E('verde_claro',x+r*.6,y+r*.75,r*.55,r*.22,-35);
    for(i=0;i<n;i++){a=360*i/n;E(c[0],x+Math.cos(a*Math.PI/180)*r*.62,y+Math.sin(a*Math.PI/180)*r*.62,r*.46,r*.3,a)}
    if(d>0)for(i=0;i<n;i++){a=360*i/n;E('rosa_claro',x+Math.cos(a*Math.PI/180)*r*.66,y+Math.sin(a*Math.PI/180)*r*.66,r*.22,r*.13,a)}
    E(c[1],x,y,r*.38);if(d>1)E('amarelo',x,y,r*.19);
  }
  function borboleta(x,y,r,d){
    var c=duas(VIVAS),l;
    for(l=-1;l<=1;l+=2){
      E(c[0],x+l*r*.52,y-r*.28,r*.52,r*.4,-25*l);E(c[1],x+l*r*.6,y-r*.32,r*.27,r*.2,-25*l);
      E(c[0],x+l*r*.4,y+r*.38,r*.38,r*.32,30*l);E(c[1],x+l*r*.43,y+r*.4,r*.18,r*.16);
      if(d>0)E('amarelo',x+l*r*.62,y-r*.34,r*.11);
    }
    E('marrom_escuro',x,y,r*.13,r*.66);
  }
  function peixe(x,y,r,d){
    var c=duas(VIVAS),l=rnd()<.5?1:-1;
    P(c[1],[[x-l*r*.55,y],[x-l*r*1.1,y-r*.55],[x-l*r*.9,y],[x-l*r*1.1,y+r*.55]]);
    P(c[1],[[x-l*r*.3,y-r*.35],[x+l*r*.05,y-r*.85],[x+l*r*.35,y-r*.33]]);
    E(c[0],x,y,r*.78,r*.52);
    E(c[1],x-l*r*.3,y,r*.13,r*.44);if(d>0)E(c[1],x+l*r*.02,y,r*.13,r*.5);
    E('branco',x+l*r*.45,y-r*.12,r*.19);E('noite',x+l*r*.5,y-r*.12,r*.09);
    if(d>1)E('ceu_palido',x+l*r*.95,y-r*.55,r*.14);
  }
  function balao(x,y,r,d){
    var c=duas(VIVAS);
    E(c[0],x,y-r*.3,r*.68,r*.76);E(c[1],x,y-r*.3,r*.46,r*.76);E('amarelo',x,y-r*.3,r*(d>0?.24:.18),r*.76);
    if(d>1)E('branco',x,y-r*.3,r*.09,r*.76);
    P('marrom_escuro',[[x-r*.26,y+r*.4],[x+r*.26,y+r*.4],[x+r*.16,y+r*.68],[x-r*.16,y+r*.68]]);
    R('marrom',x-r*.24,y+r*.66,r*.48,r*.3);R('bege',x-r*.27,y+r*.64,r*.54,r*.1);
  }
  function bola(x,y,r,d){
    var c=duas(['vermelho','verde','ouro','azul','roxo','turquesa']);
    R('cinza',x-r*.2,y-r*.95,r*.4,r*.3);E(c[0],x,y,r*.75);E(c[1],x,y,r*.75,r*.26);
    if(d>0){estrela('branco',x,y,r*.24)}
    if(d>1){E('amarelo',x,y-r*.46,r*.13);E('amarelo',x,y+r*.46,r*.13)}
    E('ceu_palido',x-r*.35,y-r*.35,r*.14,r*.2,40);
  }
  function presente(x,y,r,d){
    var c=duas(['vermelho','verde','azul','roxo','rosa','turquesa','ouro']);
    R(c[0],x-r*.72,y-r*.3,r*1.44,r*1.1);R(c[1],x-r*.82,y-r*.5,r*1.64,r*.3);R(c[1],x-r*.14,y-r*.5,r*.28,r*1.3);
    E(c[1],x-r*.3,y-r*.68,r*.32,r*.18,25);E(c[1],x+r*.3,y-r*.68,r*.32,r*.18,-25);E('amarelo',x,y-r*.6,r*.14);
    if(d>0){estrela('branco',x-r*.43,y+r*.3,r*.2);estrela('branco',x+r*.43,y+r*.3,r*.2)}
  }
  function pinheiro(x,y,r,d){
    R('marrom',x-r*.12,y+r*.55,r*.24,r*.4);
    ['verde_escuro','verde','verde_claro'].forEach(function(c,i){var b=y+r*(.62-i*.45),l=r*(.75-i*.16);P(c,[[x-l,b],[x,b-r*.72],[x+l,b]])});
    estrela('ouro',x,y-r*.95,r*.25);
    if(d>0)for(var i=0;i<4;i++)E(um(['vermelho','amarelo','azul','rosa']),x+(i%2?1:-1)*r*(.2+i*.05),y-r*.25+i*r*.24,r*.11);
  }
  function casa(x,y,r,d){
    var c=duas(['vermelho','roxo','laranja','turquesa','azul','vinho']),parede=um(['creme','rosa_claro','ceu_palido','pessego','bege']);
    R('tijolo',x+r*.3,y-r*.8,r*.18,r*.45);R(parede,x-r*.7,y-r*.2,r*1.4,r*1.05);
    P(c[0],[[x-r*.85,y-r*.2],[x,y-r*.9],[x+r*.85,y-r*.2]]);P(c[1],[[x-r*.42,y-r*.55],[x,y-r*.9],[x+r*.42,y-r*.55]]);
    R('marrom',x-r*.14,y+r*.3,r*.28,r*.55);
    [-.6,.24].forEach(function(dx){
      R('marrom_escuro',x+r*dx,y,r*.36,r*.36);
      if(d>0){for(var i=0;i<2;i++)for(var j=0;j<2;j++)R('amarelo',x+r*(dx+.045+i*.155),y+r*(.045+j*.155),r*.115,r*.115)}
      else R('amarelo',x+r*(dx+.06),y+r*.06,r*.24,r*.24);
    });
    if(d>1){E('verde',x-r*.62,y+r*.85,r*.26,r*.17);E('verde',x+r*.62,y+r*.85,r*.26,r*.17)}
  }
  function planeta(x,y,r,d){
    var c=duas(VIVAS);
    E(c[0],x,y,r*.66);E(c[1],x,y-r*.3,r*.52,r*.13);E(c[1],x,y+r*.28,r*.56,r*.13);
    if(d>0||rnd()<.5)E('amarelo',x,y+r*.02,r*1.02,r*.16,-18);
    if(d>1){E('pessego',x-r*.2,y-r*.02,r*.17);E('creme',x+r*.25,y+r*.5,r*.11)}
  }
  function foguete(x,y,r,d){
    var c=um(['vermelho','azul','roxo','verde','laranja']);
    P(c,[[x-r*.3,y+r*.1],[x-r*.72,y+r*.7],[x-r*.3,y+r*.55]]);P(c,[[x+r*.3,y+r*.1],[x+r*.72,y+r*.7],[x+r*.3,y+r*.55]]);
    P('laranja',[[x-r*.24,y+r*.55],[x+r*.24,y+r*.55],[x,y+r]]);P('amarelo',[[x-r*.12,y+r*.6],[x+r*.12,y+r*.6],[x,y+r*.85]]);
    E('cinza_claro',x,y,r*.36,r*.72);P(c,[[x-r*.27,y-r*.45],[x,y-r*.92],[x+r*.27,y-r*.45]]);
    E('cinza_escuro',x,y-r*.1,r*.2);E('azul_claro',x,y-r*.1,r*.13);if(d>0)R(c,x-r*.32,y+r*.25,r*.64,r*.13);
  }
  function sorvete(x,y,r,d){
    var c=duas(['rosa','verde_claro','lilas','amarelo','turquesa','pessego','vermelho']);
    P('areia',[[x-r*.45,y+r*.1],[x+r*.45,y+r*.1],[x,y+r]]);
    if(d>0){P('marrom',[[x-r*.3,y+r*.4],[x+r*.3,y+r*.4],[x+r*.2,y+r*.55],[x-r*.2,y+r*.55]])}
    E(c[0],x,y-r*.08,r*.52,r*.38);E(c[1],x,y-r*.45,r*.4,r*.34);E('vermelho',x,y-r*.82,r*.16);
    if(d>1){E('branco',x-r*.2,y-r*.5,r*.09);E('branco',x+r*.22,y-r*.12,r*.09)}
  }
  function cupcake(x,y,r,d){
    var c=um(['rosa','lilas','turquesa','branco','amarelo']),f=um(['roxo','vermelho','azul','marrom','verde']);
    P(f,[[x-r*.6,y+r*.15],[x+r*.6,y+r*.15],[x+r*.4,y+r*.9],[x-r*.4,y+r*.9]]);
    if(d>0)for(var i=-1;i<=1;i++)R('creme',x+i*r*.27-r*.06,y+r*.2,r*.12,r*.65);
    E(c,x,y,r*.72,r*.3);E(c,x,y-r*.3,r*.5,r*.26);E(c,x,y-r*.55,r*.28,r*.2);E('vermelho',x,y-r*.78,r*.17);
    if(d>1)for(var k=0;k<4;k++)E(um(['ouro','verde','azul','vermelho']),x+(k-1.5)*r*.28,y-r*.04,r*.09);
  }
  function gato(x,y,r,d){
    var c=um(['laranja','cinza','ouro','marrom','cinza_escuro','bege']),l;
    for(l=-1;l<=1;l+=2){P(c,[[x+l*r*.72,y-r*.2],[x+l*r*.7,y-r*.92],[x+l*r*.2,y-r*.58]]);P('rosa',[[x+l*r*.6,y-r*.45],[x+l*r*.6,y-r*.72],[x+l*r*.38,y-r*.58]])}
    E(c,x,y,r*.8,r*.68);E('creme',x,y+r*.3,r*.46,r*.3);
    for(l=-1;l<=1;l+=2){E('verde_claro',x+l*r*.3,y-r*.12,r*.18,r*.21);E('noite',x+l*r*.3,y-r*.11,r*.08,r*.15)}
    P('rosa',[[x-r*.12,y+r*.18],[x+r*.12,y+r*.18],[x,y+r*.33]]);
    if(d>0)for(l=-1;l<=1;l+=2){R('branco',x+(l<0?-r*.9:r*.3),y+r*.3,r*.6,r*.08)}
    if(d>1){P('vermelho',[[x-r*.35,y+r*.62],[x,y+r*.75],[x-r*.35,y+r*.9]]);P('vermelho',[[x+r*.35,y+r*.62],[x,y+r*.75],[x+r*.35,y+r*.9]]);E('amarelo',x,y+r*.76,r*.12)}
  }
  function mandala(x,y,r,d){
    var c=[um(VIVAS),um(VIVAS),um(VIVAS),um(['amarelo','creme','rosa_claro','lilas'])],n=8,i,a;
    estrela(c[0],x,y,r,n,.72);E(c[3],x,y,r*.72);
    for(i=0;i<n;i++){a=360*i/n;E(c[1],x+Math.cos(a*Math.PI/180)*r*.47,y+Math.sin(a*Math.PI/180)*r*.47,r*.26,r*.13,a)}
    E(c[2],x,y,r*.3);estrela(c[3],x,y,r*.27,d>0?8:5,.5);if(d>1)E(c[0],x,y,r*.11);
  }

  /* cada tema: céu (do alto para baixo), chão opcional, peças e enfeite miúdo entre elas */
  var TEMAS=[
    ['Jardim',['azul_claro','ceu_palido','verde_claro','verde'],[flor,flor,borboleta],'branco'],
    ['Fundo do mar',['turquesa','azul','azul_escuro','noite'],[peixe],'ceu_palido'],
    ['Balões',['azul','azul_claro','ceu_palido','pessego'],[balao,balao,borboleta],'branco'],
    ['Natal',['vinho','vermelho','vinho','marrom_escuro'],[bola,presente,pinheiro],'branco'],
    ['Vila à noite',['noite','azul_escuro','roxo','verde_escuro'],[casa,casa,pinheiro],'amarelo'],
    ['Galáxia',['noite','azul_escuro','roxo','noite'],[planeta,foguete],'amarelo'],
    ['Doces',['pessego','creme','rosa_claro','lilas'],[cupcake,sorvete],'vermelho'],
    ['Gatinhos',['lilas','rosa_claro','pessego','creme'],[gato,gato,flor],'roxo'],
    ['Mandalas',['noite','azul_escuro','roxo','vinho'],[mandala],'ouro']
  ];

  function desenhos(n){
    var T=TEMAS[(n-1)%TEMAS.length],d=Math.min(2,(n-1)/TEMAS.length|0); // a cada volta nos temas, mais detalhe
    var k=Math.min(n-1,24),cols=Math.min(7,3+Math.ceil(k/6)),lins=Math.round(cols*1.4),cw=1000/cols,ch=1400/lins,i,j;
    fundo(T[1],320,1180);
    var miudos=10+k*4;
    for(i=0;i<miudos;i++)estrela(T[3],30+rnd()*940,30+rnd()*1340,13+rnd()*9,4+(rnd()*3|0),.45,rnd()*3);
    for(j=0;j<lins;j++)for(i=0;i<cols;i++){
      var r=Math.min(cw,ch)*(.38+rnd()*.05);
      um(T[2])((i+.5)*cw+(rnd()-.5)*cw*.08,(j+.5)*ch+(rnd()-.5)*ch*.08,r,d);
    }
    return T[0];
  }

  /* onde cabe o número: mapa de partes em metade do tamanho e o ponto mais fundo de cada pedaço visível */
  var LW=500,LH=700;
  function mapa(shapes){
    var m=new Int16Array(LW*LH);
    shapes.forEach(function(s,id){
      var p=s[1],n=p.length,y0=1e9,y1=-1e9,i;
      for(i=0;i<n;i++){y0=Math.min(y0,p[i][1]/2);y1=Math.max(y1,p[i][1]/2)}
      for(var y=Math.max(0,Math.floor(y0));y<=Math.min(LH-1,Math.ceil(y1));y++){
        var xs=[],c=y+.5;
        for(i=0;i<n;i++){
          var ax=p[i][0]/2,ay=p[i][1]/2,bx=p[(i+1)%n][0]/2,by=p[(i+1)%n][1]/2;
          if((ay<=c&&by>c)||(by<=c&&ay>c))xs.push(ax+(c-ay)/(by-ay)*(bx-ax));
        }
        xs.sort(function(a,b){return a-b});
        for(i=0;i+1<xs.length;i+=2){var a=Math.max(0,Math.round(xs[i])),b=Math.min(LW,Math.round(xs[i+1]));if(b>a)m.fill(id+1,y*LW+a,y*LW+b)}
      }
    });
    return m;
  }
  function numeros(shapes){
    var m=mapa(shapes),d=new Int32Array(LW*LH),x,y,i;
    for(y=0,i=0;y<LH;y++)for(x=0;x<LW;x++,i++)
      d[i]=(!x||!y||x===LW-1||y===LH-1||m[i-1]!==m[i]||m[i+1]!==m[i]||m[i-LW]!==m[i]||m[i+LW]!==m[i])?0:1e6;
    function ve(j,c){if(d[j]+c<d[i])d[i]=d[j]+c}
    for(y=1;y<LH-1;y++)for(x=1;x<LW-1;x++){i=y*LW+x;if(d[i]){ve(i-1,3);ve(i-LW,3);ve(i-LW-1,4);ve(i-LW+1,4)}}
    for(y=LH-2;y>0;y--)for(x=LW-2;x>0;x--){i=y*LW+x;if(d[i]){ve(i+1,3);ve(i+LW,3);ve(i+LW+1,4);ve(i+LW-1,4)}}
    var lab=shapes.map(function(){return []}),visto=new Uint8Array(LW*LH),pilha=new Int32Array(LW*LH);
    for(var s=0;s<LW*LH;s++){
      if(visto[s]||!m[s])continue;
      var id=m[s],top=0,melhor=s;pilha[top++]=s;visto[s]=1;
      while(top){
        var q=pilha[--top],qx=q%LW,v=[qx?q-1:-1,qx<LW-1?q+1:-1,q-LW,q+LW];
        if(d[q]>d[melhor])melhor=q;
        for(var k=0;k<4;k++){var z=v[k];if(z>=0&&z<LW*LH&&!visto[z]&&m[z]===id){visto[z]=1;pilha[top++]=z}}
      }
      var raio=Math.round(d[melhor]/3*2)+1;
      if(raio>=7)lab[id-1].push((melhor%LW)*2+1,(melhor/LW|0)*2+1,raio);
    }
    return lab;
  }

  return function(n){
    S=[];rnd=sorte(n*7919+13);
    var tema=desenhos(n),shapes=S,labs;
    for(;;){
      labs=numeros(shapes);
      var fica=shapes.filter(function(_,i){return labs[i].length});
      if(fica.length===shapes.length)break;
      shapes=fica;
    }
    var nomes=Object.keys(CORES),usadas=[];
    shapes.forEach(function(s){if(usadas.indexOf(s[0])<0)usadas.push(s[0])});
    usadas.sort(function(a,b){return nomes.indexOf(a)-nomes.indexOf(b)});
    return {nome:'Nível '+n+' · '+tema,cores:usadas.map(function(c){return CORES[c]}),
      f:shapes.map(function(s,i){return [usadas.indexOf(s[0]),s[1].map(function(q){return q[0]+' '+q[1]}).join(' '),labs[i]]})};
  };
})();
