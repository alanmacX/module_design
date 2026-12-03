(function(root){
  'use strict';
  const {coursesOnDay,timeText,teachingDayLabel}=FridgeCore.load('CapabilityData');
  const {petLessonPosition}=FridgeCore.load('PetTimetableScene');
  const dir=new URL('./assets/',document.currentScript.src);
  const clock=lesson=>timeText(lesson.start)+'–'+timeText(lesson.end);
  function model(cap,tick){
    const selected=petLessonPosition(cap,tick,false);
    const today=coursesOnDay(cap,tick);
    const active=today.find(lesson=>lesson.start<=tick&&tick<lesson.end);
    const upcoming=today.find(x=>x.start>tick);
    if(active){
      return {phase:'class',caption:'本节',title:active.title,room:active.location,
        clock:clock(active),next:upcoming,pet:'rest'};
    }
    if(upcoming){
      return {phase:'next',caption:'下一节',title:upcoming.title,room:upcoming.location,
        clock:clock(upcoming),next:today.find(x=>x.start>upcoming.start),pet:'happy'};
    }
    if(selected.kind==='setup')return {phase:'off',caption:'',title:'还没导入课表',pet:'sleep'};
    const tomorrow=selected.kind==='done'?selected.next:null;
    if(tomorrow)return {phase:'off',caption:'明日第一节',title:tomorrow.title,room:tomorrow.location,
      clock:clock(tomorrow),pet:'sleep'};
    return {phase:'off',caption:'',title:today.length?'今日下课':teachingDayLabel(cap,tick)||'今天无课',pet:'sleep'};
  }
  function el(tag,cls,txt){
    const e=document.createElement(tag);if(cls)e.className=cls;if(txt)e.textContent=txt;return e;
  }
  function graphic(src,cls){
    const i=el('img',cls);i.src=new URL(src+'.webp',dir).href;i.alt='';i.draggable=false;return i;
  }
  function roomLabel(room){
    const r=el('p','room');r.title=room;
    const parts=room.match(/^(.+?)\s+([A-Z]{0,5}[-–]?\d{2,5}[A-Z]?)$/i);
    if(parts)r.append(el('span','building',parts[1]),el('b','room-no',parts[2]));
    else r.textContent=room;
    return r;
  }
  function create(aspect){
    const card=el('article','widget');card.dataset.aspect=aspect;
    const rear=el('div','ticket rear'),edge=el('div','rear-print'),thenTime=el('time','rear-time'),thenName=el('div','rear-name');
    edge.append(thenTime,thenName);rear.append(edge);
    const main=el('div','ticket front'),heading=el('div','front-print');
    const caption=el('div','status'),name=el('div','course-name'),timing=el('div','timing'),when=el('time','clock'),loc=el('div','location');
    timing.append(when,loc);heading.append(caption,name,timing);main.append(heading);
    const hug=el('div','character');
    card.append(rear,main,hug);
    let prev,key;
    return {el:card,update(m){
      card.dataset.phase=m.phase;
      card.dataset.next=String(Boolean(m.next));
      card.dataset.long=String([...m.title].length>11);
      card.setAttribute('aria-label',[m.caption,m.title,m.clock,m.room,m.next&&'随后 '+timeText(m.next.start)+' '+m.next.title].filter(Boolean).join('，'));
      caption.textContent=m.caption||'';caption.hidden=!m.caption;
      name.textContent=m.title;name.title=m.title;
      when.textContent=m.clock||'';when.hidden=!m.clock;
      loc.replaceChildren(...(m.room?[roomLabel(m.room)]:[]));
      timing.hidden=!(m.clock||m.room);
      rear.hidden=!m.next;
      if(m.next){
        thenTime.textContent=timeText(m.next.start);
        thenName.textContent=m.next.title;thenName.title=m.next.title;
        rear.setAttribute('aria-label','随后');
      }else{thenTime.textContent=thenName.textContent='';}
      if(prev!==m.pet){hug.replaceChildren(graphic('pet-'+m.pet,'pet'));prev=m.pet;}
      const stamp=m.phase+'·'+m.title+'·'+(m.clock||'');
      if(key!==undefined&&key!==stamp&&!root.matchMedia('(prefers-reduced-motion:reduce)').matches){
        main.getAnimations().forEach(a=>a.cancel());
        main.animate([{transform:'translateY(6%) rotate(-2deg)',opacity:.64},{transform:'translateY(0) rotate(0)',opacity:1}],{duration:245,easing:'cubic-bezier(.24,.65,.28,1)'});
      }
      key=stamp;
    }};
  }
  const item=(id,day,name,start,end,room)=>({id,day,name,start,end,room,firstWeek:1,lastWeek:18,parity:0});
  const demo={k:'timetable',semester:'2026-09-07',skipHolidays:true,courses:[
    item('os',4,'操作系统原理','14:00','15:35','博易楼 A302'),
    item('db',4,'数据库原理','16:00','17:35','博易楼 B108'),
    item('net',5,'计算机网络','08:00','09:35','郁文楼 A204')
  ]};
  function sampleTime(minute){return new Date(2026,11,3,0,minute).getTime();}
  const q=new URLSearchParams(location.search);
  const sheet=q.has('sheet');
  document.documentElement.toggleAttribute('data-sheet',sheet);
  const list=document.getElementById('specimens');
  function pair(m){
    const row=el('section','grid pair');
    const cards=['square','wide'].map(create);
    for(const c of cards){c.update(m);row.append(c.el);}
    list.append(row);
    return cards;
  }
  if(sheet){
    for(const n of [882,946,1095])pair(model(demo,sampleTime(n)));
  }else{
    const input=document.getElementById('clock');
    const out=document.getElementById('now');
    const cards=pair(model(demo,sampleTime(+input.value)));
    const draw=()=>{
      const t=sampleTime(+input.value);
      out.value=timeText(t);
      const state=model(demo,t);
      cards.forEach(c=>c.update(state));
    };
    input.addEventListener('input',draw);
    for(const button of document.querySelectorAll('button[data-tick]')){
      button.addEventListener('click',()=>{input.value=button.dataset.tick;draw();});
    }
    draw();
  }
  list.setAttribute('aria-busy','false');
  root.FridgePetCourse=Object.freeze({model,create,demo,sampleTime});
})(globalThis);
