(function (global) {
  'use strict';
  // Refer to the official CDN for public review; never commit distribution
  // copies of the album images as application assets.
  const thumbnails={
    'ray-of-light.jpg':'https://is1-ssl.mzstatic.com/image/thumb/Music115/v4/dd/2b/8d/dd2b8d84-e032-94d2-473a-3f8efd18fe36/dj.rwfgroxa.jpg/600x600bb.jpg',
    'faye-wong-97.jpg':'https://is1-ssl.mzstatic.com/image/thumb/Music124/v4/6f/75/54/6f75544f-1d55-b5d1-40e2-1c2fde6e0925/1997.jpg/600x600bb.jpg',
    'homogenic.jpg':'https://is1-ssl.mzstatic.com/image/thumb/Music126/v4/7f/bd/d0/7fbdd0e0-c588-ef4b-a6dd-4dca21f8b41f/081227607364.jpg/600x600bb.jpg',
    'the-visitors.jpg':'https://is1-ssl.mzstatic.com/image/thumb/Music124/v4/e0/9b/13/e09b134a-0de4-f95d-d751-cf10cea4f343/12UMGIM11986.rgb.jpg/600x600bb.jpg'
  };
  const presets=[
    {id:'ray',file:'ray-of-light.jpg',title:'Ray of Light',artist:'Madonna',source:'https://music.apple.com/us/album/ray-of-light/952887'},
    {id:'faye',file:'faye-wong-97.jpg',title:'王菲97',artist:'王菲',source:'https://music.apple.com/us/album/%E7%8E%8B%E8%8F%B297/965768005'},
    {id:'bjork',file:'homogenic.jpg',title:'Homogenic',artist:'Björk',source:'https://music.apple.com/us/album/homogenic/20833577'},
    {id:'abba',file:'the-visitors.jpg',title:'The Visitors',artist:'ABBA',source:'https://music.apple.com/us/album/the-visitors-deluxe-edition/1440715246'}
  ].map(p=>Object.freeze({...p,cover:thumbnails[p.file]}));
  const fallback={light:'#575c5a',wall:'#282d2d',floor:'#131619',paper:'#c8c0ae'};
  const make=(name,cls,txt)=>{
    const e=document.createElement(name);
    if(cls)e.className=cls;
    if(txt)e.textContent=txt;
    return e;
  };
  const mix=(a,b,t)=>a.map((x,i)=>Math.round(x+(b[i]-x)*t));
  const css=rgb=>'rgb('+rgb.join(' ')+')';
  function materials(img){
    try {
      const c=document.createElement('canvas');
      c.width=c.height=30;
      const ctx=c.getContext('2d',{willReadFrequently:true});ctx.drawImage(img,0,0,30,30);
      const d=ctx.getImageData(0,0,30,30).data, bins=Array.from({length:13},()=>({rgb:[0,0,0],n:0,score:0}));
      for(let i=0;i<d.length;i+=4){
        if(d[i+3]<160)continue;
        const p=[d[i],d[i+1],d[i+2]], [r,g,b]=p, mx=Math.max(...p), mn=Math.min(...p), sat=mx-mn;
        const l=(mx+mn)/2;
        if(l<22||l>241)continue;
        const h=sat?((mx===r?(g-b)/sat:mx===g?2+(b-r)/sat:4+(r-g)/sat)+6)%6:0;
        const bin=bins[sat<18?12:Math.floor(h*2)];
        bin.n++;bin.score+=1+Math.min(sat/105,2)*(l>66?1:.75);
        for(let j=0;j<3;j++)bin.rgb[j]+=p[j];
      }
      const key=bins.reduce((a,b)=>a.score>=b.score?a:b);
      if(!key.n)return fallback;
      const hue=key.rgb.map(v=>Math.round(v/key.n));
      const neutral=[15,19,22];
      return {light:css(mix(hue,neutral,.42)),wall:css(mix(hue,neutral,.70)),floor:css(mix(hue,neutral,.90)),paper:css(mix(hue,[242,232,211],.77))};
    }catch{return fallback;}
  }
  function card(data,shape){
    const title=String(data.title||'').trim(),artist=String(data.artist||'').trim();
    const fig=make('div','record-card');
    fig.dataset.shape=shape==='wide'?'wide':'square';
    fig.setAttribute('role','img');
    fig.setAttribute('aria-label',[title,artist].filter(Boolean).join('，')||'专辑封面');
    if(title.length>16)fig.dataset.long='';
    if(!title&&!artist&&data.cover)fig.dataset.artOnly='';
    fig.append(make('div','record-shelf'),make('div','record-shadow'));
    const object=make('div','record-object'),sleeve=make('div','record-sleeve'),copy=make('div','record-copy');
    object.append(sleeve);fig.append(object,copy);
    if(title)copy.append(make('p','record-title',title));
    if(artist)copy.append(make('p','record-artist',artist));
    function empty(){
      fig.dataset.empty='';delete fig.dataset.artOnly;delete fig.dataset.long;
      fig.setAttribute('aria-label','未添加封面');
      copy.replaceChildren(make('p','record-title','未添加封面'));
      sleeve.replaceChildren();
    }
    if(!data.cover){empty();return fig;}
    const img=make('img','record-art');
    img.alt='';if(/^https?:/i.test(data.cover))img.crossOrigin='anonymous';img.src=data.cover;
    sleeve.append(img);
    img.decode().then(()=>{
      const colors=materials(img);
      for(const [key,val] of Object.entries(colors))fig.style.setProperty('--'+key,val);
      fig.dataset.artReady='';
    }).catch(empty);
    return fig;
  }
  global.FridgeSleeve=Object.freeze({presets:Object.freeze(presets),card});
})(globalThis);
