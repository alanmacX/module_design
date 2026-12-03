(function(global){
  'use strict';
  const unit=x=>Math.min(1,Math.max(0,x));
  const mix=(a,b,t)=>a+(b-a)*t;
  const edgePadding=.0875;
  const neutral=[49,52,54];
  const patch=n=>new Array(n).fill(0);
  const samples=Array.from({length:15},(_,i)=>(i-7)/7);
  const weight=samples.reduce((sum,p)=>sum+Math.exp(-2.1*p*p),0);
  const taps=samples.map(p=>[p,Math.exp(-2.1*p*p)/weight]);
  function geometry(width,height){
    const r=width/height,m=1-2*edgePadding;
    const w=r>=1?m:m*r,h=r>=1?m/r:m;
    return {x:(1-w)/2,y:(1-h)/2,w,h};
  }
  function renderFrame(image,canvas,g){
    const src=document.createElement('canvas'),dim=96;
    src.width=src.height=dim;
    const scene=src.getContext('2d',{willReadFrequently:true});
    scene.drawImage(image,0,0,dim,dim);
    const d=scene.getImageData(0,0,dim,dim).data;
    const mid=patch(3);let mass=0;
    for(let i=0;i<d.length;i+=4){
      const w=d[i+3]/255;mass+=w;for(let j=0;j<3;j++)mid[j]+=d[i+j]*w;
    }
    for(let j=0;j<3;j++)mid[j]=mass?mid[j]/mass:neutral[j];
    function sample(x,y,out,weight){
      const u=unit(x)*(dim-1),v=unit(y)*(dim-1),xx=Math.floor(u),yy=Math.floor(v);
      const a=u-xx,b=v-yy;
      for(let p=0;p<2;p++)for(let q=0;q<2;q++){
        const i=(Math.min(yy+q,dim-1)*dim+Math.min(xx+p,dim-1))*4;
        const f=(p?a:1-a)*(q?b:1-b)*weight,alpha=d[i+3]/255;
        for(let j=0;j<3;j++)out[j]+=mix(mid[j],d[i+j],alpha)*f;
      }
    }
    const n=256,c=canvas.getContext('2d',{alpha:false});
    canvas.width=canvas.height=n;
    const raster=c.createImageData(n,n),out=raster.data;
    const collar=.82/n;
    const tone=patch(3);
    for(let y=0;y<n;y++)for(let x=0;x<n;x++){
      const px=(x+.5)/n,py=(y+.5)/n,i=(y*n+x)*4;
      // Fill beneath transparent covers with the ambient stock. Only sample the actual rim.
      if(px>g.x+collar&&px<g.x+g.w-collar&&py>g.y+collar&&py<g.y+g.h-collar){
        for(let j=0;j<3;j++)out[i+j]=mix(mid[j],neutral[j],.56);
        out[i+3]=255;continue;
      }
      const u=(px-g.x)/g.w,v=(py-g.y)/g.h;
      const xx=unit(u),yy=unit(v);
      const dx=Math.abs(u-xx)*g.w,dy=Math.abs(v-yy)*g.h;
      const reach=Math.max(dx/(g.x||1),dy/(g.y||1));
      const glow=unit(reach)**.72;
      const soft=.008+.38*glow,depth=.003+.15*glow;
      tone[0]=tone[1]=tone[2]=0;
      const vertical=dx+dy>0?dx/(dx+dy):(Math.min(xx,1-xx)<Math.min(yy,1-yy)?1:0);
      const towardX=xx<.5?1:-1,towardY=yy<.5?1:-1;
      // Side-specific neighborhoods maintain different colors in different
      // parts of the rim; incident sides contribute together in the corners.
      for(const [variance,w] of taps){
        if(vertical>0){
          sample(xx+towardX*depth*.36,yy+variance*soft,tone,w*vertical*.62);
          sample(xx+towardX*depth,yy+variance*soft,tone,w*vertical*.38);
        }
        if(vertical<1){
          sample(xx+variance*soft,yy+towardY*depth*.36,tone,w*(1-vertical)*.62);
          sample(xx+variance*soft,yy+towardY*depth,tone,w*(1-vertical)*.38);
        }
      }
      const bleed=.18*glow*glow,falloff=1-.086*glow*glow;
      for(let j=0;j<3;j++)out[i+j]=mix(tone[j],mid[j],bleed)*falloff;
      out[i+3]=255;
    }
    c.putImageData(raster,0,0);
  }
  function card(data,shape='square'){
    if(shape!=='square')return null;
    const card=document.createElement('div');
    card.className='ambient-card';
    card.dataset.shape='square';
    card.setAttribute('role','img');
    card.setAttribute('aria-label',[data.title,data.artist].filter(Boolean).join('，')||'专辑封面');
    const empty=()=>{
      card.dataset.empty='';card.replaceChildren();card.setAttribute('aria-label','未添加封面');
    };
    if(!data.cover){empty();return card;}
    const backdrop=document.createElement('canvas');
    backdrop.setAttribute('aria-hidden','true');
    const original=document.createElement('img');original.alt='';original.className='ambient-cover';
    if(/^https?:/i.test(data.cover))original.crossOrigin='anonymous';
    original.src=data.cover;
    card.append(backdrop,original);
    original.decode().then(()=>{
      const g=geometry(original.naturalWidth,original.naturalHeight);
      for(const [key,val] of Object.entries(g))card.style.setProperty('--'+key,100*val+'%');
      try{renderFrame(original,backdrop,g);card.dataset.ambientReady='';}
      catch{backdrop.remove();}
      card.dataset.artReady='';
    }).catch(empty);
    return card;
  }
  global.FridgeAmbient=Object.freeze({card});
})(globalThis);
