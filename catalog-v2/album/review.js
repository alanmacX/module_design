'use strict';
document.documentElement.toggleAttribute('data-sheet',new URLSearchParams(location.search).has('sheet'));
const records=document.querySelector('#records'),selector=document.querySelector('#album-design');
const requested=new URLSearchParams(location.search).get('design');
selector.value=['ink','ambient'].includes(requested)?requested:'sleeve';
let imported,activeUrl,generation=0;
function row(album){
  const el=document.createElement('section');
  el.className='record-row';
  el.setAttribute('aria-label',album.title||'自选封面');
  if(selector.value==='ambient')el.append(FridgeAmbient.card(album));
  else {
    const engine=selector.value==='ink'?FridgeInk:FridgeSleeve;
    el.append(engine.card(album,'square'),engine.card(album,'wide'));
  }
  return el;
}
function draw(){
  const title=selector.selectedOptions[0].textContent;
  document.documentElement.toggleAttribute('data-cover-only',selector.value==='ambient');
  document.querySelector('#design-name').textContent=title;
  document.title='FridgeMemo · '+title;
  records.replaceChildren(...[...(imported?[imported]:[]),...FridgeSleeve.presets].map(row));
}
selector.addEventListener('change',draw);
draw();
const form=document.querySelector('form'),status=form.querySelector('output');
form.addEventListener('submit',async event=>{
  event.preventDefault();
  const di=new FormData(form),file=di.get('cover'),req=++generation;
  if(!file?.size||file.size>20*1024*1024){status.textContent='请选择一张不超过 20 MB 的图片。';return;}
  const url=URL.createObjectURL(file),im=new Image();
  im.src=url;
  try{await im.decode();}catch{
    URL.revokeObjectURL(url);if(req===generation)status.textContent='读取失败，原预览未改动。';return;
  }
  if(req!==generation){URL.revokeObjectURL(url);return;}
  if(activeUrl)URL.revokeObjectURL(activeUrl);
  imported={cover:url,title:di.get('title'),artist:di.get('artist')};
  activeUrl=url;draw();status.textContent='已更新预览。图片没有上传。';
});
