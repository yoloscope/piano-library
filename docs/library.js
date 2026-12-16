'use strict';
const $=id=>document.getElementById(id);
const icon=name=>'<svg aria-hidden="true"><use href="#'+name+'"/></svg>';
const read=(key,fallback)=>{try{return JSON.parse(localStorage.getItem('piano.v2.'+key))??fallback}catch{return fallback}};
const position=s=>{
 const p=read(s.id,null);
 return p&&Number.isInteger(p.bar)&&p.bar>=1&&p.bar<=s.length?p:null;
};
const ordered=()=>songs.slice().sort((a,b)=>(position(b)?.updated||0)-(position(a)?.updated||0));
const edition=s=>songs.some(other=>other!==s&&other.title===s.title&&other.artist===s.artist)?s.edition||s.level+'版':'';
const titleWithEdition=s=>[s.title,edition(s)].filter(Boolean).join(' · ');
const favorites=new Set(read('favorites',[]));
let song=ordered()[0],listening=null,onlyHearts=false;
const audio=$('audio'),dock=document.querySelector('.dock');
const hasAudio=s=>s===listening&&!audio.paused;
const link=s=>s.id+'.html'+(position(s)?'?resume=1':'');
const pad=n=>String(n).padStart(2,'0');
const time=t=>Math.floor(t/60)+':'+pad(Math.floor(t%60));
function feature(){
 const p=position(song);
 $('feature').className=song.cover;
 $('kicker').innerHTML=icon(p?'clock':'music')+(p?'接着练习　/　第 '+p.bar+' 小节':song===songs[0]?'新收录':'曲目推荐');
 $('title').textContent=song.title;
 $('by').textContent=song.subtitle+(song.artist===song.subtitle?'':'   /   '+song.artist);
 $('info').textContent=song.type+'　·　'+song.level+'　·　'+song.shortKey+'　·　'+song.tempoText+' BPM';
 $('practice').innerHTML=(p?'继续练习':'开始练习')+icon('go');
 $('practice').href=link(song);
 $('number').textContent=pad(songs.indexOf(song)+1)+' / '+pad(songs.length);
 $('switch').hidden=songs.length<2;
 sync();
}
function sync(){
 const playing=hasAudio(song);
 $('listen').innerHTML=icon(playing?'pause':'play')+(playing?'暂停试听':song===listening&&audio.currentTime>0?'继续试听':'试听全曲');
 $('audioPlay').innerHTML=icon(audio.paused?'play':'pause');
 $('audioPlay').setAttribute('aria-label',audio.paused?'继续试听':'暂停试听');
 document.querySelectorAll('.art').forEach(btn=>{
    const s=songs.find(v=>v.id===btn.dataset.id),on=hasAudio(s);
    btn.classList.toggle('playing',on);
    btn.innerHTML=icon(on?'pause':'play');
    btn.setAttribute('aria-label',(on?'暂停试听 ':'试听 ')+titleWithEdition(s));
 });
}
function filterKey(x){return x.normalize('NFKC').toLowerCase().replace(/[. ·&’'_-]/g,'')}
function show(){
 const term=filterKey($('q').value);
 const rows=songs.filter(s=>(!onlyHearts||favorites.has(s.id))&&filterKey([s.title,s.subtitle,s.artist,s.search,s.type,s.key,s.level].join(' ')).includes(term));
 $('items').replaceChildren();
 $('heading').textContent=term?'搜索结果':onlyHearts?'我的收藏':'全部曲谱';
 $('count').textContent=rows.length+' 份';
 $('favorites').setAttribute('aria-pressed',onlyHearts);
 $('empty').hidden=!!rows.length;
 $('empty').querySelector('p').textContent=term?'没有找到匹配的曲谱。':'点曲目旁边的爱心即可收藏。';
 for(const s of rows){
   const row=document.createElement('div'),p=position(s);
   row.className='track';
   row.innerHTML='<button class="art '+s.cover+'"></button><a class="details"><strong></strong><small></small></a>'+
     '<span class="genre"></span><span class="tone"></span><span class="tempo"></span><span class="length"></span>'+
     '<button class="like">'+icon('heart')+'</button><a class="pdf">'+icon('file')+'<span>琴谱</span></a><a class="enter">跟弹'+icon('arrow')+'</a>';
   const part=sel=>row.querySelector(sel);
   part('.art').dataset.id=s.id;part('.art').onclick=()=>play(s);
   part('strong').textContent=s.title;
   part('small').textContent=[edition(s)||s.artist,s.type,p?'第 '+p.bar+' 小节':''].filter(Boolean).join(' · ');
   part('.genre').textContent=s.level;
   part('.tone').textContent=s.shortKey;
   part('.tempo').textContent=s.tempoText+' BPM';
   part('.length').textContent=s.length+' 小节';
   part('.details').href=part('.enter').href=link(s);
   part('.enter').setAttribute('aria-label','跟弹 '+titleWithEdition(s));
   part('.pdf').href=s.id+'.pdf';
   part('.pdf').target='_blank';part('.pdf').rel='noopener';
   part('.pdf').setAttribute('aria-label','打开 '+titleWithEdition(s)+' 琴谱');
   const heart=part('.like');
   function updateHeart(){
     heart.setAttribute('aria-pressed',favorites.has(s.id));
     heart.setAttribute('aria-label',(favorites.has(s.id)?'取消收藏 ':'收藏 ')+titleWithEdition(s));
     heart.title=heart.getAttribute('aria-label');
   }
   updateHeart();
   heart.onclick=()=>{
      if(favorites.has(s.id))favorites.delete(s.id);else favorites.add(s.id);
      try{localStorage.setItem('piano.v2.favorites',JSON.stringify([...favorites]))}
      catch{notify('当前浏览器只能临时保存收藏。')}
      if(onlyHearts)show();else updateHeart();
   };
   $('items').append(row);
 }
 sync();
}
let timer;
function notify(message){
 $('notice').textContent=message;clearTimeout(timer);
 timer=setTimeout(()=>$('notice').textContent='',3400);
}
function play(s){
 if(hasAudio(s)){audio.pause();return}
 if(s!==listening){
    audio.pause();listening=s;audio.src=s.audio;
    dock.querySelector('strong').textContent=s.title;
    dock.querySelector('small').textContent=[edition(s),'钢琴示范'].filter(Boolean).join(' · ');
    $('current').textContent='0:00';$('duration').textContent='–:––';$('progress').value=0;
 }
 dock.hidden=false;
 audio.play().catch(err=>{if(err.name!=='AbortError')notify('暂时无法试听，请打开跟弹页播放。')});
}
function closePlayer(){audio.pause();audio.removeAttribute('src');audio.load();listening=null;dock.hidden=true;sync()}
audio.onplay=audio.onpause=sync;audio.onended=closePlayer;
audio.onloadedmetadata=()=>{$('duration').textContent=time(audio.duration);$('progress').max=audio.duration};
audio.ontimeupdate=()=>{$('progress').value=audio.currentTime;$('current').textContent=time(audio.currentTime)};
$('progress').oninput=()=>{if(Number.isFinite(audio.duration))audio.currentTime=+$('progress').value};
$('audioPlay').onclick=()=>{if(listening)play(listening)};
$('listen').onclick=()=>play(song);$('stop').onclick=closePlayer;
function turn(n){song=songs[(songs.indexOf(song)+n+songs.length)%songs.length];feature()}
$('back').onclick=()=>turn(-1);$('forward').onclick=()=>turn(1);
$('favorites').onclick=()=>{onlyHearts=!onlyHearts;show()};
$('clear').onclick=()=>{onlyHearts=false;$('q').value='';show()};
$('q').oninput=show;
$('tablet').onclick=()=>$('openQR').showModal();
$('hideQR').onclick=()=>$('openQR').close();
$('openQR').onclick=e=>{if(e.target!==$('openQR'))return;const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close()};
window.addEventListener('pagehide',closePlayer);
window.addEventListener('pageshow',()=>{song=ordered()[0];feature();show()});
window.addEventListener('storage',()=>{favorites.clear();for(const id of read('favorites',[]))favorites.add(id);feature();show()});
feature();show();
