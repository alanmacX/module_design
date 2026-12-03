'use strict';
const approved=Object.freeze([
  {id:'album-sleeve-stage',name:'唱片封套',group:'album',look:'sleeve',engine:FridgeSleeve},
  {id:'album-ink',name:'对开',group:'album',look:'ink',engine:FridgeInk},
  {id:'album-ambient',name:'纯封面',group:'album',look:'ambient',engine:FridgeAmbient,squareOnly:true},
  {id:'pet-weather-3d',name:'小贴天气',group:'pet',url:'../xiaotie-studio/weather/'},
  {id:'pet-course-slip',name:'小贴课签',group:'pet',url:'../xiaotie-studio/course/'}
]);
const tabs=document.querySelector('#tabs'),grid=document.querySelector('#grid');
const groupLabels={all:'全部',album:'音乐专辑',pet:'小贴空间'};
const initialGroup=new URLSearchParams(location.search).get('group');
let current=['album','pet'].includes(initialGroup)?initialGroup:'all';
function get(id){return document.getElementById(id).value;}
function node(tag,cls,words){
  const e=document.createElement(tag);
  if(cls)e.className=cls;
  if(words)e.textContent=words;
  return e;
}
function applicable(aspect){return approved.filter(x=>aspect!=='wide'||!x.squareOnly);}
function tabBar(){
  const options=applicable(get('aspect')==='2'?'wide':'square');
  const activeElement=document.activeElement;
  const restore=tabs.contains(activeElement)?activeElement.dataset.key:null;
  tabs.replaceChildren(...Object.entries(groupLabels).map(([id,name])=>{
    const count=options.filter(model=>id==='all'||model.group===id).length;
    const b=node('button','tab',name+' ('+count+')');
    b.type='button';b.dataset.key=id;b.setAttribute('aria-pressed',String(current===id));
    b.addEventListener('click',()=>{current=id;draw();});return b;
  }));
  if(restore)tabs.querySelector('[data-key="'+restore+'"]').focus();
}
function draw(){
  const aspect=get('aspect')==='2'?'wide':'square',mode=get('mode');
  document.documentElement.style.setProperty('--size',get('size')+'px');
  document.documentElement.style.setProperty('--ratio',aspect==='wide'?'2 / 1':'1 / 1');
  const options=applicable(aspect).filter(x=>current==='all'||x.group===current);
  const albumMode=current==='pet';
  for(const id of ['size','mode','aspect'])document.getElementById(id).disabled=albumMode;
  document.getElementById('title').textContent='FridgeMemo · 已定稿模板';
  const selected=FridgeSleeve.presets[mode==='invalid'?1:0];
  const album=mode==='empty'?{}:mode==='long'?{...selected,title:'选一段很长的标题来测试不同尺寸的排版'}:selected;
  grid.replaceChildren(...options.map(def=>{
    const a=node('article');a.dataset.id=def.id;
    if(def.engine){
      const frame=node('figure'),meta=node('div','meta'),link=node('a','','换封面试试');
      link.href='album/?design='+def.look;
      frame.append(def.engine.card(album,aspect));meta.append(node('strong','',def.name),link);a.append(frame,meta);
    }else{
      const link=node('a','pet-entry');link.href=def.url;
      link.append(node('strong','',def.name),node('span','','打开预览'));a.append(link);
    }
    return a;
  }));
  tabBar();
}
for(const id of ['aspect','size','mode'])document.getElementById(id).addEventListener('change',draw);
draw();
