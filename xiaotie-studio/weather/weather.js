const states = Object.freeze({
  sunny:  { label:'晴',  temp:11 },
  cloudy: { label:'多云',temp:9 },
  rain:   { label:'小雨',temp:6 },
  snow:   { label:'小雪',temp:-2 }
});
const petAssets = new URL('./assets/', import.meta.url);
const iconAssets = new URL('./assets/', import.meta.url);
function node(tag, className, content) {
  const el = document.createElement(tag);
  if (className) el.className=className;
  if (content) el.textContent=content;
  return el;
}
function card(key, aspect) {
  const {label,temp}=states[key], wide=aspect==='wide';
  const degree=String(temp).replace('-','−')+'°';
  const el=node('div',`widget pet ${aspect}`);
  el.dataset.condition=key;
  el.setAttribute('role','img');
  el.setAttribute('aria-label',`小贴天气：杭州，${label}，${temp} 度`);
  const reading=node('div','pet-weather');
  const icon=node('img','weather-icon');
  icon.src=new URL(key+'.webp',iconAssets).href;
  icon.alt='';
  icon.width=360;
  icon.height=360;
  if(wide) reading.append(node('div','city','杭州'));
  const metrics=node('div','weather-reading');
  metrics.append(icon,node('span','temp',degree));
  reading.append(metrics);
  if(wide) reading.append(node('div','condition',label));
  const character=node('img','pet-avatar');
  character.src=new URL((wide?'pet-happy':'pet-rest')+'.webp',petAssets).href;
  character.alt='';
  character.width=360;
  character.height=360;
  el.append(character,reading);
  return el;
}
for(const entry of document.querySelectorAll('[data-weather-pair]')){
  const key=entry.dataset.weatherPair;
  if(!Object.hasOwn(states,key)) continue;
  entry.classList.add('grid');
  entry.replaceChildren(card(key,'square'),card(key,'wide'));
}
