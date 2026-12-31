'use strict';
const $=id=>document.getElementById(id);
const strings={
 ru:{layoutHeading:'Тип ролика',layoutPhone:'Объёмный смартфон',layoutKinetic:'Крупная типографика',layoutFlow:'Схема обработки',layoutChat:'Переписка',layoutClassic:'Старый шаблон',layoutHint:'Меняет композицию и движение объектов.',styleHeading:'Цветовая палитра',styleTech:'Технологичный',styleNeon:'Неон',styleStudio:'Тёплый',styleClassic:'Классика',styleHint:'Палитра меняет цвета выбранной композиции. Старый шаблон сохраняет оригинальные цвета.',subtitle:'Редактор вертикальных роликов',local:'Локально · CPU',eyebrow:'01 / СЦЕНАРИЙ',hero:'Создай свой ролик',intro:'Заполни диалог, настрой финал, проверь кадр и собери MP4.',demo:'Загрузить демо',save:'Сохранить JSON',load:'Открыть JSON',headlines:'Заголовок и канал',title:'Заголовок',accent:'Акцентная строка',channel:'Название переписки',sectionLang:'Язык подписей сцен',messages:'Реплики',add:'+ Реплика',timing:'Время появления в секундах. Соседние реплики — не ближе 0,5 с.',ending:'Финальная карточка',summary:'Заголовок финала',result:'Результат',details:'Детали (до 3 строк)',cta:'Призыв к действию',finish:'Начало финала, сек',duration:'Длительность, сек',previewLabel:'02 / ПРЕДПРОСМОТР',frame:'Кадр',chatFrame:'Диалог',endFrame:'Финал',refresh:'Обновить',render:'Собрать MP4',download:'Скачать MP4',hint:'Полный рендер выполняется на процессоре. Демо содержит вымышленную переписку.',at:'Секунды',side:'Сторона',customer:'Клиент',business:'Бизнес',message:'Текст реплики',remove:'Удалить реплику',processing:'Сборка ролика',ready:'Готово! Можно скачать последний результат.',previewReady:'Предпросмотр обновлён.',wait:'Подготовка...',invalid:'Проверь поля: ',needMessage:'Добавь хотя бы одну реплику.',newText:'Новая реплика'},
 en:{layoutHeading:'Video layout',layoutPhone:'Floating phone',layoutKinetic:'Kinetic type',layoutFlow:'Workflow',layoutChat:'Chat',layoutClassic:'Legacy template',layoutHint:'Changes the composition and motion.',styleHeading:'Color palette',styleTech:'Tech',styleNeon:'Neon',styleStudio:'Warm studio',styleClassic:'Classic',styleHint:'Palette changes colors within the selected layout. The legacy template retains its original colors.',subtitle:'Vertical video editor',local:'Local · CPU',eyebrow:'01 / SCENARIO',hero:'Make your own reel',intro:'Edit the chat, customize the ending, preview a frame and render an MP4.',demo:'Load demo',save:'Save JSON',load:'Open JSON',headlines:'Title and channel',title:'Title',accent:'Accent line',channel:'Conversation name',sectionLang:'Scene label language',messages:'Messages',add:'+ Message',timing:'Appearance time in seconds. Space messages at least 0.5 seconds apart.',ending:'Final card',summary:'Summary headline',result:'Result',details:'Details (up to 3 lines)',cta:'Call to action',finish:'Final card starts, s',duration:'Duration, s',previewLabel:'02 / PREVIEW',frame:'Frame',chatFrame:'Chat',endFrame:'Ending',refresh:'Refresh',render:'Render MP4',download:'Download MP4',hint:'Full video rendering uses your CPU. The demo conversation is fictional.',at:'Seconds',side:'Speaker',customer:'Customer',business:'Business',message:'Message text',remove:'Remove message',processing:'Rendering video',ready:'Ready! Download the last result.',previewReady:'Preview updated.',wait:'Preparing...',invalid:'Check the fields: ',needMessage:'Add at least one message.',newText:'New message'}
};
Object.assign(strings.ru,{timelineHeading:'Монтажная шкала',timelineHint:'Начало сцены в секундах. Первая начинается с 0. Тип, цвет и переход задаются для каждой сцены.',sceneAdd:'+ Сцена',sceneAuto:'Автомонтаж',sceneSingle:'Одна сцена',sceneStart:'Начало, сек',sceneLayout:'Тип сцены',scenePalette:'Цвет',sceneTransition:'Переход',sceneMedia:'Материал',layoutMesh:'3D-объект',layoutCharacter:'Робот',layoutMedia:'Фото / видео',transitionCut:'Смена кадра',transitionFade:'Растворение',transitionSlide:'Сдвиг',scenePreview:'Кадр',sceneRemove:'Удалить сцену',mediaHeading:'Свои фото и видео',mediaHint:'Загрузи JPG, PNG или MP4, затем выбери «Фото / видео» в сцене. Видео без исходного звука, до первых 15 секунд, повторяется при необходимости.',importPhoto:'+ Фото',importVideo:'+ Видео',chooseMedia:'Выбрать материал',mediaEmpty:'Материалов пока нет',uploading:'Подготовка файла...',voiceHeading:'Озвучка',voiceHint:'Бесплатный системный голос Windows (если установлен русский или английский голос) перестраивает тайминги. Можно импортировать свою озвучку.',voiceGenerate:'Озвучить и синхронизировать',voiceImport:'+ WAV / MP3',voiceClear:'Убрать озвучку',voiceNone:'Без голоса: звуковые эффекты',voiceActive:'Озвучка подключена. После изменения текста или времени создай её заново.',voiceManual:'Импортированный голос начинается с 0. Настрой тайминг реплик вручную.'});
Object.assign(strings.en,{timelineHeading:'Scene timeline',timelineHint:'Scene start in seconds. First starts at 0. Choose layout, palette and transition for each scene.',sceneAdd:'+ Scene',sceneAuto:'Auto montage',sceneSingle:'One scene',sceneStart:'Start, s',sceneLayout:'Layout',scenePalette:'Palette',sceneTransition:'Transition',sceneMedia:'Media',layoutMesh:'3D object',layoutCharacter:'Robot',layoutMedia:'Photo / video',transitionCut:'Cut',transitionFade:'Dissolve',transitionSlide:'Slide',scenePreview:'Preview',sceneRemove:'Remove scene',mediaHeading:'Your photos and videos',mediaHint:'Import JPG, PNG or MP4, then choose Photo / video for a scene. Video is muted, first 15 seconds, loops if needed.',importPhoto:'+ Photo',importVideo:'+ Video',chooseMedia:'Choose media',mediaEmpty:'No media imported',uploading:'Preparing file...',voiceHeading:'Voiceover',voiceHint:'Free offline Windows system voice (if installed) adjusts timings. You can also import your voiceover.',voiceGenerate:'Speak and sync',voiceImport:'+ WAV / MP3',voiceClear:'Remove voiceover',voiceNone:'No voice: sound effects',voiceActive:'Voice connected. Regenerate after editing text or timing.',voiceManual:'Imported voice starts at 0. Adjust message timing manually.'});
Object.assign(strings.ru,{briefHeading:'Ролик по заданию',briefHint:'Локальный шаблонизатор: опиши бизнес, проблему, решение и призыв. Проверь текст перед публикацией.',briefVoice:'Добавить озвучку Piper при сборке',briefCreate:'Создать сценарий',briefRender:'Создать и собрать MP4',layoutGlass:'3D стеклянная панель',voiceProvider:'Движок голоса',voiceHint:'Piper — бесплатная нейросетевая русская речь. Один раз запусти INSTALL_PIPER.cmd с интернетом. Windows SAPI и импорт WAV/MP3 доступны без Piper.',captionEnabled:'Показывать субтитры',captionHint:'Синхронизация по длительности фраз. Разбивка на слова приблизительная.'});
Object.assign(strings.en,{briefHeading:'Video from a brief',briefHint:'Local Russian rule-based template: enter topic, problem, solution and CTA. Review before publishing.',briefVoice:'Add Piper voice when rendering',briefCreate:'Create scenario',briefRender:'Create and render MP4',layoutGlass:'3D glass dashboard',voiceProvider:'Voice engine',voiceHint:'Optional Russian Piper neural voice: run INSTALL_PIPER.cmd once with internet. Windows SAPI and WAV/MP3 import remain available.',captionEnabled:'Show captions',captionHint:'Timing follows measured speech phrases. Word grouping is approximate.'});
const layouts=[['glass','layoutGlass'],['phone','layoutPhone'],['kinetic','layoutKinetic'],['flow','layoutFlow'],['mesh','layoutMesh'],['character','layoutCharacter'],['media','layoutMedia'],['chat','layoutChat'],['classic','layoutClassic']];
const palettes=[['tech','styleTech'],['neon','styleNeon'],['studio','styleStudio']];
const transitions=[['cut','transitionCut'],['fade','transitionFade'],['slide','transitionSlide']];
let assets=[],voice=[],working=false,voiceManual=false,captions=[],captionSignature="";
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
 s.scenes=sceneSpecs();
 if(!s.scenes.length)throw Error('Add at least one scene');
 s.style=s.scenes[0].style;s.layout=s.scenes[0].layout;s.voice=voice;
 s.messages=Array.from($('messages').children).map(e=>({at:e.querySelector('.msgat').valueAsNumber,me:e.querySelector('.msgside').value==='1',t:e.querySelector('.msgbody').value.trim()}));
 if(!s.messages.length)throw Error(tr('needMessage'));
 s.details=$('details').value.split(/\r?\n/).map(x=>x.trim()).filter(Boolean);
 s.finish=$('finish').valueAsNumber;s.duration=$('duration').valueAsNumber;s.caption_enabled=$('caption-enabled').checked;
 if(captionSignature===signature(s)&&captions.length)s.captions=captions;
 return s;
}
function signature(s){return JSON.stringify([s.messages,s.finish,s.duration,s.summary,s.result,s.details,s.cta]);}
function setSpec(s){
 if (!s || !Array.isArray(s.messages) || !Array.isArray(s.details))throw Error('Invalid JSON scenario.');
 if(!s.messages.every(m=>m&&typeof m.t==='string'&&typeof m.at==='number'&&typeof m.me==='boolean'))throw Error('Invalid messages.');
 for(const id of fields)$(id).value=s[id]??'';
 const style=['tech','neon','studio'].includes(s.style)?s.style:'tech';
 const layout=layouts.some(v=>v[0]===s.layout)?s.layout:(s.style==='classic'?'classic':'chat');
 const list=Array.isArray(s.scenes)&&s.scenes.length?s.scenes:[{at:0,layout,style,transition:'cut',asset:s.asset}];
 $('scenes').replaceChildren();list.forEach(sceneRow);voice=Array.isArray(s.voice)?s.voice:[];voiceManual=false;updateVoice();
 $('language').value=s.language==='en'?'en':'ru';$('details').value=s.details.join('\n');
 $('finish').value=s.finish??'';$('duration').value=s.duration??'';$('messages').replaceChildren();s.messages.forEach(row);$('caption-enabled').checked=!!s.caption_enabled;captions=Array.isArray(s.captions)?s.captions:[];captionSignature=signature(s);seek(Math.max(0,Number(s.finish)-.2));
}
async function request(path,data){
 const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 if(!r.ok){const e=await r.json();throw Error(e.error||'Request failed.')}return r;
}
function selectField(items,value,cls){const e=document.createElement('select');e.className=cls;items.forEach(([val,key])=>{const o=document.createElement('option');o.value=val;o.dataset.t=key;o.textContent=tr(key);e.append(o)});e.value=value;return e}
function mediaOptions(e,id){e.replaceChildren();let empty=document.createElement('option');empty.value='';empty.dataset.t='chooseMedia';empty.textContent=tr('chooseMedia');e.append(empty);assets.filter(a=>a.kind!=='audio').forEach(a=>{let o=document.createElement('option');o.value=a.id;o.textContent=a.name;e.append(o)});if(id&&!assets.some(a=>a.id===id)){let o=document.createElement('option');o.value=id;o.textContent='Missing media';e.append(o)}e.value=id||''}
function sceneRow(sc){
 const e=document.createElement('div');e.className='scene-row';
 const at=input('number',sc.at);at.className='scene-at';at.min='0';at.max='89.5';at.step='.1';
 const mode=selectField(layouts,sc.layout||'phone','scene-layout');const pal=selectField(palettes,sc.style==='classic'?'tech':sc.style||'tech','scene-style');const trans=selectField(transitions,sc.transition||'fade','scene-transition');
 const media=document.createElement('select');media.className='scene-asset';mediaOptions(media,sc.asset);const mediaLabel=label('sceneMedia',media,'scene-media');mediaLabel.hidden=mode.value!=='media';
 const controls=document.createElement('div');controls.className='scene-controls';
 for(const [key,fn] of [['scenePreview',()=>seek(at.valueAsNumber+.5)],['sceneRemove',()=>{e.remove();schedule()}]]){const b=document.createElement('button');b.type='button';b.className='quiet';b.dataset.t=key;b.textContent=tr(key);b.addEventListener('click',fn);controls.append(b)}
 mode.addEventListener('change',()=>{mediaLabel.hidden=mode.value!=='media';schedule()});
 e.append(label('sceneStart',at),label('sceneLayout',mode),label('scenePalette',pal),label('sceneTransition',trans),mediaLabel,controls);$('scenes').append(e);
}
function sceneSpecs(){return Array.from($('scenes').children).map(e=>{const a={at:e.querySelector('.scene-at').valueAsNumber,layout:e.querySelector('.scene-layout').value,style:e.querySelector('.scene-style').value,transition:e.querySelector('.scene-transition').value};if(a.layout==='media')a.asset=e.querySelector('.scene-asset').value;return a})}
function updateTimeline(){const strip=$('timeline-strip');strip.replaceChildren();const dur=$('duration').valueAsNumber;if(!Number.isFinite(dur)||dur<=0)return;const rows=sceneSpecs();rows.forEach((s,i)=>{const end=rows[i+1]?.at??dur;if(!Number.isFinite(s.at)||end<=s.at)return;let b=document.createElement('button');b.type='button';b.className='scene-segment '+s.style;b.style.flexGrow=String(Math.max(.5,end-s.at));b.textContent=(i+1)+' · '+tr(layouts.find(x=>x[0]===s.layout)?.[1]||'layoutChat');b.title=Number(s.at).toFixed(1)+'–'+Number(end).toFixed(1)+' s';b.addEventListener('click',()=>seek(s.at+Math.min(.6,(end-s.at)/2)));strip.append(b)})}
async function refreshAssets(){const r=await fetch('/api/assets');if(!r.ok)throw Error('Could not load media list');assets=(await r.json()).assets;document.querySelectorAll('.scene-asset').forEach(e=>mediaOptions(e,e.value));$('asset-list').textContent=assets.filter(a=>a.kind!=='audio').map(a=>a.name).join(' · ')||tr('mediaEmpty')}
function updateVoice(){$('voice-info').textContent=voice.length?(voiceManual?tr('voiceManual'):tr('voiceActive')):tr('voiceNone')}
async function uploadMedia(file,kind){if(working||busy)return;working=true;status(tr('uploading'));try{const r=await fetch('/api/assets/'+kind,{method:'POST',headers:{'Content-Type':'application/octet-stream','X-Media-Name':encodeURIComponent(file.name)},body:file});const data=await r.json();if(!r.ok)throw Error(data.error||'Upload failed');await refreshAssets();if(kind==='audio'){voice=[{asset:data.id,at:0}];captions=[];captionSignature='';voiceManual=true;$('duration').value=Math.min(90,Math.max($('duration').valueAsNumber,Math.ceil(data.duration*10)/10));updateVoice();}else{const row=Array.from($('scenes').children).find(e=>e.querySelector('.scene-layout').value==='media'&&!e.querySelector('.scene-asset').value);if(row)row.querySelector('.scene-asset').value=data.id}status(file.name);schedule()}catch(e){status(e.message,true)}finally{working=false}}
function updateSeek(){
 let d=$('duration').valueAsNumber;
 $('time').max=Number.isFinite(d)&&d>0?Math.min(d,90):90;
 $('timeLabel').value=Number($('time').value).toFixed(1)+' s';
}
function seek(t){updateSeek();$('time').value=Math.min(Math.max(0,t),Number($('time').max));updateSeek();schedule()}
function schedule(){clearTimeout(timer);updateSeek();updateTimeline();timer=setTimeout(preview,260)}
async function preview(){
 const n=++generation;
 try{
  const r=await request('/api/preview',{spec:getSpec(),at:Number($('time').value)});
  const blob=await r.blob();if(n!==generation)return;
  if(previewUrl)URL.revokeObjectURL(previewUrl);previewUrl=URL.createObjectURL(blob);
  $('preview').src=previewUrl;$('preview').hidden=false;$('video').pause();$('video').hidden=true;
  if(!busy&&!working)status(tr('previewReady'));
 }catch(e){if(n===generation&&!busy&&!working)status(tr('invalid')+e.message,true)}
}
function translate(){
 document.documentElement.lang=lang;
 document.querySelectorAll('[data-t]').forEach(e=>{e.textContent=tr(e.dataset.t)});
 document.querySelectorAll('[data-aria]').forEach(e=>e.setAttribute('aria-label',tr(e.dataset.aria)));
 $('lang').textContent=lang==='ru'?'EN':'РУ';updateTimeline();updateVoice();refreshAssets().catch(()=>{});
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
 if(busy||working)return;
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
$('scene-add').addEventListener('click',()=>{const rows=sceneSpecs();const dur=$('duration').valueAsNumber;const last=rows.at(-1)?.at??-2;const at=rows.length?Math.min(last+2,dur-.5):0;if(at<last+.5)return status('Extend the duration or move a scene earlier.',true);sceneRow({at,layout:'phone',style:'tech',transition:'fade'});schedule()});
$('scene-single').addEventListener('click',()=>{const first=sceneSpecs()[0]||{layout:'phone',style:'tech'};$('scenes').replaceChildren();sceneRow({...first,at:0,transition:'cut'});schedule()});
$('scene-auto').addEventListener('click',()=>{try{const s=getSpec();const out=[{at:0,layout:'phone',style:'tech',transition:'cut'}];const modes=['glass','character','kinetic','chat'];let j=0;for(const m of s.messages.slice(1,5)){if(m.at>=out.at(-1).at+.5&&m.at<s.finish-.4)out.push({at:m.at,layout:modes[j++%modes.length],style:j%2?'neon':'tech',transition:j%2?'slide':'fade'})}if(s.finish>=out.at(-1).at+.5)out.push({at:s.finish,layout:'flow',style:'tech',transition:'fade'});$('scenes').replaceChildren();out.forEach(sceneRow);schedule()}catch(e){status(e.message,true)}});
for(const [id,kind] of [['import-photo','image'],['import-video','video'],['import-audio','audio']])$(id).addEventListener('change',async e=>{const file=e.target.files[0];if(file)await uploadMedia(file,kind);e.target.value=''});
$('voice-clear').addEventListener('click',()=>{voice=[];captions=[];captionSignature='';voiceManual=false;updateVoice();schedule()});
$('voice-generate').addEventListener('click',async()=>{if(busy||working)return;working=true;const b=$('voice-generate');b.disabled=true;status(tr('wait'));try{const r=await request('/api/voice',{spec:getSpec(),provider:$('voice-provider').value});await refreshAssets();setSpec(await r.json());status(tr('voiceActive'))}catch(e){status(e.message,true)}finally{working=false;b.disabled=false}});
async function createBrief(renderNow){if(working||busy)return;working=true;status(tr('wait'));try{const r=await request('/api/brief',{text:$('brief').value});setSpec(await r.json());seek(.8);if(renderNow&&$('brief-voice').checked){const audio=await request('/api/voice',{spec:getSpec(),provider:'piper'});await refreshAssets();setSpec(await audio.json());seek(.8)}working=false;if(renderNow)$('render').click()}catch(e){status(e.message,true)}finally{working=false}}
$('brief-create').addEventListener('click',()=>createBrief(false));
$('brief-render').addEventListener('click',()=>createBrief(true));
translate();refreshAssets().then(demo).catch(demo);
