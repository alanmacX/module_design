(function(global){
  'use strict';
  const cap=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
  const lin=x=>(x/=255)<=.04045?x/12.92:((x+.055)/1.055)**2.4;
  const srgb=x=>Math.round(255*cap(x<=.0031308?12.92*x:1.055*x**(1/2.4)-.055));
  const lum=rgb=>rgb.map(lin).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);
  const contrast=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);};
  const css=a=>'rgb('+a.join(' ')+')';
  const mix=(a,b,t)=>a.map((x,i)=>Math.round(x+(b[i]-x)*t));
  function oklab(rgb){
    const [r,g,b]=rgb.map(lin);
    const l=Math.cbrt(.4122214708*r+.5363325363*g+.0514459929*b);
    const m=Math.cbrt(.2119034982*r+.6806995451*g+.1073969566*b);
    const s=Math.cbrt(.0883024619*r+.2817188376*g+.6299787005*b);
    return [.2104542553*l+.793617785*m-.0040720468*s,1.9779984951*l-2.428592205*m+.4505937099*s,.0259040371*l+.7827717662*m-.808675766*s];
  }
  function linear([L,A,B]){
    const l=(L+.3963377774*A+.2158037573*B)**3;
    const m=(L-.1055613458*A-.0638541728*B)**3;
    const s=(L-.0894841775*A-1.291485548*B)**3;
    return [4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.707614701*s];
  }
  function fit(l,c,h){
    for(let i=0;i<25;i++,c*=.88){
      const v=linear([l,c*Math.cos(h),c*Math.sin(h)]);
      if(v.every(x=>x>=-.00001&&x<=1.00001))return v.map(srgb);
    }
    return linear([l,0,0]).map(srgb);
  }
  const chroma=p=>Math.hypot(p[1],p[2]);
  const delta=(a,b)=>Math.hypot((a[0]-b[0])*.8,a[1]-b[1],a[2]-b[2]);
  const hue=p=>Math.atan2(p[2],p[1]);
  function colors(bytes){
    const bins=new Map();let total=0;
    for(let i=0;i<bytes.length;i+=4){
      if(bytes[i+3]<160)continue;
      const p=oklab([bytes[i],bytes[i+1],bytes[i+2]]),key=p.map(x=>Math.round(x/.068)).join('/');
      const bin=bins.get(key)||{p:[0,0,0],n:0};
      bin.n++;total++;
      for(let j=0;j<3;j++)bin.p[j]+=p[j];
      bins.set(key,bin);
    }
    if(!total)return null;
    const samples=[...bins.values()].map(d=>({p:d.p.map(v=>v/d.n),n:d.n}));
    const candidates=samples.filter(x=>x.n>=Math.max(2,total*.007));
    const points=candidates.length?candidates:samples;
    const expanded=points.map(seed=>{
      let p=[0,0,0],n=0;
      for(const s of samples)if(delta(seed.p,s.p)<.072){
        n+=s.n;for(let j=0;j<3;j++)p[j]+=s.p[j]*s.n;
      }
      return {p:p.map(x=>x/n),n};
    });
    const distinct=(a,b)=>Math.abs(Math.atan2(Math.sin(hue(a)-hue(b)),Math.cos(hue(a)-hue(b))));
    const maxC=Math.max(...expanded.map(x=>chroma(x.p)));
    const primaryScore=x=>{
      const c=chroma(x.p),L=x.p[0];
      return (x.n/total)**.74*(.35+(maxC>.043?c**1.05*17:.3))*(L<.23?.35:L>.94?.63:1);
    };
    const a=expanded.reduce((best,x)=>primaryScore(x)>primaryScore(best)?x:best).p;
    const alternates=expanded.filter(x=>delta(a,x.p)>.092&&(distinct(a,x.p)>.63||chroma(x.p)<.030||chroma(a)<.030));
    const secondaryScore=x=> .78*(x.n/total)**.65+Math.min(1,delta(a,x.p)*3)*.26+Math.min(chroma(x.p),.2)*.55;
    const b=alternates.length?alternates.reduce((best,x)=>secondaryScore(x)>secondaryScore(best)?x:best).p:a;
    const relevant=expanded.filter(x=>x.n>total*.022&&chroma(x.p)>.055&&distinct(a,x.p)>.82);
    const accent=relevant.length?relevant.reduce((top,x)=>chroma(x.p)*x.n**.31>chroma(top.p)*top.n**.31?x:top).p:b;
    const A=chroma(a),B=chroma(accent),mono=maxC<.052;
    const dark=a[0]<.48&&A>.075;
    const field=fit(dark?.30:.91,mono?cap(A*.25,0,.018):cap((dark?A:B)*(dark?.60:.44),0,.081),hue(dark?a:accent));
    const stock=fit(mono?.68:cap(a[0]*.77+.095,.43,.70),mono?cap(A*.32,0,.024):cap(A*1.14,.038,.182),hue(a));
    const fold=fit(mono?.47:cap(accent[0]*.68+.16,.39,.67),mono?cap(B*.35,0,.019):cap(B*1.09,.032,.17),hue(accent));
    const white=[255,248,236],black=[22,27,27];
    const picked=contrast(white,field)>contrast(black,field)?white:black;
    const title=contrast(picked,field)>=4.5?picked:(lum(field)>.1791?[0,0,0]:[255,255,255]);
    let artist=title;
    for(let t=.08;t<=.4;t+=.04){
      const blend=mix(title,field,t);
      if(contrast(blend,field)<4.5)break;
      artist=blend;
    }
    return {field,stock,fold,title,artist};
  }
  function el(name,cls,txt){
    const node=document.createElement(name);
    if(cls)node.className=cls;if(txt)node.textContent=txt;return node;
  }
  function paletteOnly(fig,img){
    // Use a detached scratch canvas only to read a thumbnail. The visible
    // artwork is always its original image, even when sampling is blocked.
    const sample=document.createElement('canvas');sample.width=sample.height=32;
    const ctx=sample.getContext('2d',{willReadFrequently:true});
    ctx.drawImage(img,0,0,32,32);
    const palette=colors(ctx.getImageData(0,0,32,32).data);
    if(palette)for(const [key,rgb] of Object.entries(palette))fig.style.setProperty('--'+key,css(rgb));
  }
  function card(data,shape){
    const title=String(data.title||'').trim(),artist=String(data.artist||'').trim();
    const fig=el('div','ink-card'),copy=el('div','ink-copy'),headline=el('p','ink-title',title);
    fig.dataset.shape=shape==='wide'?'wide':'square';
    fig.setAttribute('role','img');
    fig.setAttribute('aria-label',[title,artist].filter(Boolean).join('，')||'专辑封面');
    if(title.length>16)fig.dataset.long='';
    if(/\p{Script=Han}/u.test(title))fig.dataset.eastAsian='';
    if(!title&&!artist&&data.cover)fig.dataset.artOnly='';
    fig.append(el('div','ink-stock'),el('div','ink-fold'),copy);
    if(title){
      if(shape==='wide'&&title.length<=16&&/\s/.test(title)){
        const words=title.split(/\s+/);
        let split=1,score=Infinity;
        for(let i=1;i<words.length;i++){
          const delta=Math.abs(words.slice(0,i).join(' ').length-words.slice(i).join(' ').length);
          if(delta<score){score=delta;split=i;}
        }
        headline.replaceChildren(el('span','',words.slice(0,split).join(' ')),el('span','',words.slice(split).join(' ')));
      }
      copy.append(headline);
    }
    if(artist)copy.append(el('p','ink-artist',artist));
    const empty=()=>{
      fig.dataset.empty='';
      delete fig.dataset.artOnly;delete fig.dataset.long;
      fig.setAttribute('aria-label','未添加封面');
      copy.replaceChildren(el('p','ink-title','未添加封面'));
    };
    if(!data.cover){empty();return fig;}
    if(title){
      const ruler=document.createElement('canvas').getContext('2d');
      const resize=()=>{
        if(!fig.isConnected||!copy.clientWidth||fig.hasAttribute('data-empty'))return;
        headline.style.fontSize='';
        if(fig.hasAttribute('data-long')||!ruler)return;
        const style=getComputedStyle(headline);
        let size=parseFloat(style.fontSize);
        const min=fig.clientWidth*(shape==='wide'?.054:.070);
        const lines=headline.children.length?[...headline.children].map(el=>el.textContent):[title];
        const textWidth=()=>{
          ruler.font=`${style.fontStyle} 600 ${size}px ${style.fontFamily}`;
          return Math.max(...lines.map(line=>ruler.measureText(line).width));
        };
        while(size>min&&textWidth()>copy.clientWidth*.965)size-=.5;
        headline.style.fontSize=size+'px';
      };
      (document.fonts?.ready||Promise.resolve()).then(resize);
      if(global.ResizeObserver){
        const o=new ResizeObserver(()=>{if(!fig.isConnected)o.disconnect();else resize();});o.observe(fig);
      }
    }
    const image=el('img','ink-art');
    image.alt='';
    if(/^https?:/i.test(data.cover))image.crossOrigin='anonymous';
    image.src=data.cover;fig.append(image);
    image.decode().then(()=>{
      try{paletteOnly(fig,image);}catch{/* Artwork remains visible when sampling is blocked. */}
      fig.dataset.artReady='';
    }).catch(()=>{image.remove();empty();});
    return fig;
  }
  global.FridgeInk=Object.freeze({card,colors,contrast});
})(globalThis);
