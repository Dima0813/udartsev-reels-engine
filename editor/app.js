'use strict';
const $=id=>document.getElementById(id);
const strings={
 ru:{layoutHeading:'Тип ролика',layoutPhone:'Объёмный смартфон',layoutKinetic:'Крупная типографика',layoutFlow:'Схема обработки',layoutChat:'Переписка',layoutClassic:'Старый шаблон',layoutHint:'Меняет композицию и движение объектов.',styleHeading:'Цветовая палитра',styleTech:'Технологичный',styleNeon:'Неон',styleStudio:'Тёплый',styleClassic:'Классика',styleHint:'Палитра меняет цвета выбранной композиции. Старый шаблон сохраняет оригинальные цвета.',subtitle:'Редактор вертикальных роликов',local:'Локально · CPU',eyebrow:'01 / СЦЕНАРИЙ',hero:'Создай свой ролик',intro:'Заполни диалог, настрой финал, проверь кадр и собери MP4.',demo:'Загрузить демо',save:'Сохранить JSON',load:'Открыть JSON',headlines:'Заголовок и канал',title:'Заголовок',accent:'Акцентная строка',channel:'Название переписки',sectionLang:'Язык подписей сцен',messages:'Реплики',add:'+ Реплика',timing:'Время появления в секундах. Соседние реплики — не ближе 0,5 с.',ending:'Финальная карточка',summary:'Заголовок финала',result:'Результат',details:'Детали (до 3 строк)',cta:'Призыв к действию',finish:'Начало финала, сек',duration:'Длительность, сек',previewLabel:'02 / ПРЕДПРОСМОТР',frame:'Кадр',chatFrame:'Диалог',endFrame:'Финал',refresh:'Обновить',render:'Собрать MP4',download:'Скачать MP4',hint:'Полный рендер выполняется на процессоре. Демо содержит вымышленную переписку.',at:'Секунды',side:'Сторона',customer:'Клиент',business:'Бизнес',message:'Текст реплики',remove:'Удалить реплику',processing:'Сборка ролика',ready:'Готово! Можно скачать последний результат.',previewReady:'Предпросмотр обновлён.',wait:'Подготовка...',invalid:'Проверь поля: ',needMessage:'Добавь хотя бы одну реплику.',newText:'Новая реплика'},
 en:{layoutHeading:'Video layout',layoutPhone:'Floating phone',layoutKinetic:'Kinetic type',layoutFlow:'Workflow',layoutChat:'Chat',layoutClassic:'Legacy template',layoutHint:'Changes the composition and motion.',styleHeading:'Color palette',styleTech:'Tech',styleNeon:'Neon',styleStudio:'Warm studio',styleClassic:'Classic',styleHint:'Palette changes colors within the selected layout. The legacy template retains its original colors.',subtitle:'Vertical video editor',local:'Local · CPU',eyebrow:'01 / SCENARIO',hero:'Make your own reel',intro:'Edit the chat, customize the ending, preview a frame and render an MP4.',demo:'Load demo',save:'Save JSON',load:'Open JSON',headlines:'Title and channel',title:'Title',accent:'Accent line',channel:'Conversation name',sectionLang:'Scene label language',messages:'Messages',add:'+ Message',timing:'Appearance time in seconds. Space messages at least 0.5 seconds apart.',ending:'Final card',summary:'Summary headline',result:'Result',details:'Details (up to 3 lines)',cta:'Call to action',finish:'Final card starts, s',duration:'Duration, s',previewLabel:'02 / PREVIEW',frame:'Frame',chatFrame:'Chat',endFrame:'Ending',refresh:'Refresh',render:'Render MP4',download:'Download MP4',hint:'Full video rendering uses your CPU. The demo conversation is fictional.',at:'Seconds',side:'Speaker',customer:'Customer',business:'Business',message:'Message text',remove:'Remove message',processing:'Rendering video',ready:'Ready! Download the last result.',previewReady:'Preview updated.',wait:'Preparing...',invalid:'Check the fields: ',needMessage:'Add at least one message.',newText:'New message'}
};
let lang='ru', busy=false, previewUrl=null, videoUrl=null, generation=0, timer;
const tr=k=>strings[lang][k];
const fields=['title','accent','channel','summary','result','cta'];
function status(text,error=false){$('status').textContent=text;$('status').classList.toggle('error',error)}
function input(type,value){const e=document.createElement('input');e.type=type;e.value=value;return e}
function label(key,control,cls=''){let e=document.createElement('label');if(cls)e.className=cls;let span=document.createElement('span');span.dataset.t=key;span.textContent=tr(key);e.append(span,control);return e}
function row(m){
 const e=document.createElement('div');e.className='message';
 const at=input('number',m.at);at.className='msgat';at.min='0';at.max='90';at.step='.1';
 const side=document.createElement('select');side.className='msgside';
 for(const [key,val] of [['customer','0'],['business','1']]){let o=document.createElement('option');o.value=val;o.dataset.t=key;o.textContent=tr(key);side.append(o)}
 side.value=m.me?'1':'0';
 const msg=input('text',m.t);msg.className='msgbody';msg.maxLength=240;
 const remove=document.createElement('button');remove.type='button';remove.className='quiet';remove.textContent='×';remove.dataset.aria='remove';remove.setAttribute('aria-label',tr('remove'));remove.addEventListener('click',()=>{e.remove();schedule()});
 e.append(label('at',at),label('side',side),label('message',msg,'msgtext'),remove);$('messages').append(e);
}
function getSpec(){
 let s={};for(const id of fields)s[id]=$(id).value.trim();
 s.language=$('language').value;
 s.style=document.querySelector('input[name=style]:checked').value;
 s.layout=document.querySelector('input[name=layout]:checked').value;
 s.messages=Array.from($('messages').children).map(e=>({at:e.querySelector('.msgat').valueAsNumber,me:e.querySelector('.msgside').value==='1',t:e.querySelector('.msgbody').value.trim()}));
 if(!s.messages.length)throw Error(tr('needMessage'));
 s.details=$('details').value.split(/\r?\n/).map(x=>x.trim()).filter(Boolean);
 s.finish=$('finish').valueAsNumber;s.duration=$('duration').valueAsNumber;return s;
}
function setSpec(s){
 if (!s || !Array.isArray(s.messages) || !Array.isArray(s.details))throw Error('Invalid JSON scenario.');
 if(!s.messages.every(m=>m&&typeof m.t==='string'&&typeof m.at==='number'&&typeof m.me==='boolean'))throw Error('Invalid messages.');
 for(const id of fields)$(id).value=s[id]??'';
 const style=['tech','neon','studio'].includes(s.style)?s.style:'tech';
 const layout=['phone','kinetic','flow','chat','classic'].includes(s.layout)?s.layout:(s.style==='classic'?'classic':'chat');
 document.querySelectorAll('input[name=layout]').forEach(e=>e.checked=e.value===layout);
 document.querySelectorAll('input[name=style]').forEach(e=>e.checked=e.value===style);
 $('language').value=s.language==='en'?'en':'ru';$('details').value=s.details.join('\n');
 $('finish').value=s.finish??'';$('duration').value=s.duration??'';$('messages').replaceChildren();s.messages.forEach(row);seek(Math.max(0,Number(s.finish)-.2));
}
async function request(path,data){
 const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 if(!r.ok){const e=await r.json();throw Error(e.error||'Request failed.')}return r;
}
function updateSeek(){
 let d=$('duration').valueAsNumber;
 $('time').max=Number.isFinite(d)&&d>0?Math.min(d,90):90;
 $('timeLabel').value=Number($('time').value).toFixed(1)+' s';
}
function seek(t){updateSeek();$('time').value=Math.min(Math.max(0,t),Number($('time').max));updateSeek();schedule()}
function schedule(){clearTimeout(timer);updateSeek();timer=setTimeout(preview,260)}
async function preview(){
 const n=++generation;
 try{
  const r=await request('/api/preview',{spec:getSpec(),at:Number($('time').value)});
  const blob=await r.blob();if(n!==generation)return;
  if(previewUrl)URL.revokeObjectURL(previewUrl);previewUrl=URL.createObjectURL(blob);
  $('preview').src=previewUrl;$('preview').hidden=false;$('video').pause();$('video').hidden=true;
  if(!busy)status(tr('previewReady'));
 }catch(e){if(n===generation&&!busy)status(tr('invalid')+e.message,true)}
}
function translate(){
 document.documentElement.lang=lang;
 document.querySelectorAll('[data-t]').forEach(e=>{e.textContent=tr(e.dataset.t)});
 document.querySelectorAll('[data-aria]').forEach(e=>e.setAttribute('aria-label',tr(e.dataset.aria)));
 $('lang').textContent=lang==='ru'?'EN':'РУ';
}
function downloadJson(){
 try{const b=new Blob([JSON.stringify(getSpec(),null,2)],{type:'application/json'});const url=URL.createObjectURL(b);const a=document.createElement('a');a.href=url;a.download='scenario.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000)}catch(e){status(e.message,true)}
}
async function demo(){try{const r=await fetch('/api/demo');setSpec(await r.json())}catch(e){status(e.message,true)}}
async function poll(){
 try{
  const r=await fetch('/api/status');const data=await r.json();
  if(data.state==='rendering'){status(tr('processing')+' · '+data.elapsed+' s');setTimeout(poll,1000);return}
  if(data.state==='ready'){
   const v=await fetch('/api/video');if(!v.ok)throw Error('Could not read the result.');
   if(videoUrl)URL.revokeObjectURL(videoUrl);videoUrl=URL.createObjectURL(await v.blob());
   ++generation;clearTimeout(timer);$('video').src=videoUrl;$('preview').hidden=true;$('video').hidden=false;$('download').hidden=false;status(tr('ready'));
  }else if(data.state==='error'){status(data.message,true)}
 }catch(e){status(e.message,true)}
 busy=false;$('render').disabled=false;
}
$('render').addEventListener('click',async()=>{
 if(busy)return;
 try{const spec=getSpec();busy=true;$('render').disabled=true;$('download').hidden=true;status(tr('wait'));await request('/api/render',{spec});status(tr('processing'));await poll()}catch(e){status(e.message,true);busy=false;$('render').disabled=false}
});
$('lang').addEventListener('click',()=>{lang=lang==='ru'?'en':'ru';translate()});
$('add').addEventListener('click',()=>{
 const rows=Array.from($('messages').children), prev=rows.at(-1)?.querySelector('.msgat').valueAsNumber??-.5;
 const at=Math.round((prev+1.5)*10)/10;
 if(at>87)return status('Maximum reel duration is 90 seconds.',true);
 row({at,me:rows.length%2===1,t:tr('newText')});
 $('finish').value=Math.max($('finish').valueAsNumber||0,at+1);
 $('duration').value=Math.max($('duration').valueAsNumber||0,$('finish').valueAsNumber+2);
 schedule();
});
$('reset').addEventListener('click',demo);
$('save').addEventListener('click',downloadJson);
$('load').addEventListener('change',async e=>{try{const file=e.target.files[0];if(file){if(file.size>65536)throw Error('JSON exceeds 64 KB.');setSpec(JSON.parse(await file.text()))}}catch(error){status(error.message,true)}finally{e.target.value=''}});
$('time').addEventListener('input',schedule);
$('chat-frame').addEventListener('click',()=>seek(Math.max(0,$('finish').valueAsNumber-.2)));
$('end-frame').addEventListener('click',()=>seek(Math.min($('duration').valueAsNumber-.1,$('finish').valueAsNumber+1.8)));
$('refresh').addEventListener('click',preview);
document.querySelector('.workspace').addEventListener('input',e=>{if(e.target.type!=='file')schedule()});
document.querySelector('.workspace').addEventListener('change',e=>{if(e.target.type!=='file')schedule()});
demo();
