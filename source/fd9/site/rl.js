// Deterministic timeline: every [data-i] element is styled from time t only.
const c01=x=>Math.max(0,Math.min(1,x)), out3=x=>1-Math.pow(1-x,3), out5=x=>1-Math.pow(1-x,5);
const back=x=>{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const els=()=>window.__e||(window.__e=[...document.querySelectorAll('[data-i]')].map(e=>({e,i:+e.dataset.i,o:+(e.dataset.o||999),a:e.dataset.a||'up',d:+(e.dataset.d||.36),r:+(e.dataset.r||0),x:e.dataset.x||'fade'})));
window.render=t=>{
  let sig='';
  for(const k of els()){
    const p=c01((t-k.i)/k.d), q=c01((t-k.o)/.16);
    let op=p<=0||q>=1?0:1, tf='', cl='', fl='';
    if(op){
      const m=out5(p);
      if(k.a==='up'){op=c01(p*2.5);tf=`translateY(${((1-m)*90).toFixed(1)}px)`}
      if(k.a==='left'){op=c01(p*2.5);tf=`translateX(${((1-m)*-260).toFixed(1)}px)`}
      if(k.a==='right'){op=c01(p*2.5);tf=`translateX(${((1-m)*260).toFixed(1)}px)`}
      if(k.a==='pop'){op=c01(p*3);tf=`scale(${(.35+.65*back(p)).toFixed(3)})`}
      if(k.a==='slam'){op=c01(p*4);tf=`scale(${(1+1.5*(1-m)).toFixed(3)})`;const b=(1-m)*14;if(b>.4)fl=`blur(${b.toFixed(1)}px)`}
      if(k.a==='wipe'){cl=`inset(-90% ${((1-out3(p))*112-12).toFixed(1)}% -90% -12%)`}
      if(k.a==='drop'){op=c01(p*4);tf=`translate(${((1-m)*(k.r>0?300:-300)).toFixed(1)}px,${((1-m)*-1100).toFixed(1)}px) rotate(${((1-m)*k.r*7).toFixed(2)}deg) scale(${(1+.03*c01((t-k.i)/2.2)).toFixed(4)})`}
      if(k.a==='fade'){op=p}
      if(q>0){op*=1-q;if(k.x==='down')tf+=` translateY(${(q*60).toFixed(1)}px)`;}
      if(k.r)tf+=` rotate(${k.r}deg)`;
    }
    const v=op.toFixed(3)+'|'+tf+'|'+cl+'|'+fl; sig+=v+';';
    if(k.v!==v){k.v=v;k.e.style.visibility=op?'visible':'hidden';k.e.style.opacity=op;k.e.style.transform=tf||'none';k.e.style.clipPath=cl||'none';k.e.style.filter=fl||'none'}
  }
  if(window.extra)sig+=window.extra(t);
  return sig;
};
window.ready=(async()=>{for(const f of ['500 20px Pop','600 20px Pop','700 20px Pop','800 20px Pop','900 20px Pop','600 15px Inter','40px DMS','40px Cav','40px Herr'])await document.fonts.load(f);await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()));return [...document.fonts].filter(f=>f.status==='loaded').length})();
