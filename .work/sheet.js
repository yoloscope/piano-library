// The score, moving lights and audio share the same integer or half-beat attack IDs.
// Only the visible measures are built. Moving the cursor doesn't re-engrave music.
const sheet=$('sheet'),targets=$('targets'),staffCursor=$('staffCursor');
let staffW=0,staffH=0,staffPage=null,selectedMeasure=null,activeGlyphs=[];
function staffLayout(w,h,bar,firstBar,lastBar){
 const cap=clamp(h*.148,17,24);
 const dense=!!score.staff.signs,signature=keyAt(bar);
 const reg=score.keys.filter(a=>a[0]<=bar).pop(),end=score.keys.find(a=>a[0]>bar);
 firstBar=Math.max(firstBar,reg[0]);lastBar=Math.min(lastBar,end?end[0]-1:LENGTH);
 const gap=dense?9:8;
 const sp=Math.min((h-cap)/(dense?19.6:15.9),Math.max(6.1,w/42));
 const top=cap+(dense?3.77:1.88)*sp,edge=clamp(sp,5,14),brace=edge+sp*1.6;
 const start=brace+sp*(6.6+Math.abs(signature)),space=w-start-edge;
 const minWidth=dense?Math.max(222,sp*32):Math.max(w<550?134:148,sp*17.2);
 const count=clamp(Math.floor(space/minWidth),1,Math.min(8,lastBar-firstBar+1));
 const step=Math.max(1,count-1);
 const first=Math.min(lastBar-count+1,firstBar+step*Math.floor((bar-firstBar)/step));
 const mw=space/count,pad=Math.min(mw*.16,sp*(dense?2.65:2.14));
 const unit=(mw-pad-sp*(dense?1.52:.3))/METER;
 const xAt=(b,t)=>start+(b-first)*mw+pad+t*unit;
 return {w,h,first,count,signature,gap,sp,cap,top,edge,brace,start,mw,pad,unit,xAt};
}
const fmt=x=>Math.round(x*1000)/1000;
const translate=(x,y)=>'translate('+fmt(x)+' '+fmt(y)+')';
const xy=(x,y)=>fmt(x)+' '+fmt(y);
function moveToMeasure(b){
 if(b<left/METER+1||b>right/METER)return;
 const resume=playing;
 stop();position=(b-1)*METER;origin=position;resting=false;first=true;
 paintButton();redraw();if(resume)start(false);
}
function buildScore(view){
 const {w,h,first,count,gap,signature,sp,cap,top,edge,brace,start,mw,unit,xAt}=view;
 const k=sp/180;
 // Glyph origins/stem positions come from the engraved MusicXML score.
 const glyph=(id,x,y,s)=>'<use href="#svg'+id+'" transform="'+translate(x,y)+' scale('+s+' '+(-s)+')"/>';
 const raw=score.staff;
 const common=Object.entries(raw.glyphs).map(([id,path])=>'<path id="svg'+id+'" d="'+path+'"/>').join('');
 const symbols=raw.forms.map((shape,i)=>{
   const body=shape.map(([type,x,y,t])=>{
     if(type==='|')return '<path d="M'+x+' '+y+'V'+t+'" stroke="currentColor" stroke-width="'+Math.max(18,Math.round(.93/k))+'"/>';
     if(type==='_')return '<path d="M'+x+' '+y+'H'+t+'" stroke="currentColor" stroke-width="'+Math.max(22,Math.round(.92/k))+'"/>';
     if(type==='.')return '<circle cx="'+x+'" cy="'+y+'" r="'+t+'"/>';
     return glyph(type,x,y,.72);
   }).join('');
   return '<g id="form'+i+'">'+body+'</g>';
 }).join('');
 const lines=(x,end)=>'<path class="staffLines" stroke-width="'+fmt(clamp(sp*.108,.76,1.25))+'" d="'+
     [0,1,2,3,4,gap,gap+1,gap+2,gap+3,gap+4].map(t=>'M'+xy(x,top+t*sp)+'H'+fmt(end)).join('')+'"/>';
 const column=(x,weight=1.15)=>'<path class="barLine" stroke-width="'+weight+'" d="M'+xy(x,top)+'v'+fmt((gap+4)*sp)+'"/>';
 const styleText='font-size="'+fmt(clamp(cap*.655,11,16))+'"';
 let out='<defs>'+common+symbols+'</defs>'+lines(brace,start)+column(brace,1.4);
 out+='<g fill="#ebf2fd"><path transform="'+translate(brace,top)+' scale('+k+' '+(k*(gap+4)/12)+')" stroke="#ebf2fd" stroke-width="17" stroke-linejoin="round" d="M-72 2142C-432 1602 18 1260 -252 1080C81 1260 -369 1602 -72 2142ZM-72 18C-369 558 81 900 -252 1080C18 900 -432 558 -72 18Z"/>';
 out+=glyph('E050',brace+.43*sp,top+sp*3,.72*k);
 out+=glyph('E062',brace+.43*sp,top+sp*(gap+1),.72*k);
 if(raw.signs)for(const side of ['R','L']){
    for(const [g,x,y] of raw.signs[signature][side])out+=glyph(g,brace+x*k,top+y*k+(side==='R'?0:gap*sp),.72*k);
 }
 const timeX=brace+sp*(4.14+Math.abs(signature));
 for(const base of [0,gap]){
   out+=glyph('E08'+METER,timeX,top+sp*(base+1),.72*k);
   out+=glyph('E084',timeX,top+sp*(base+3),.72*k);
 }
 out+='</g>';
 const list=document.createDocumentFragment();
 for(let i=0;i<count;i++){
   const b=first+i,entry=raw.bars[b-1],x=start+mw*i;
   const btn=document.createElement('button');
   btn.type='button';btn.className='barTarget';btn.dataset.bar=b;
   const hint='跳到第 '+b+' 小节，'+entry[0].map(a=>a[1]).join('、');
   btn.setAttribute('aria-label',hint);btn.title=hint;
   btn.style.left=(100*x/w)+'%';btn.style.width=(100*mw/w)+'%';
   btn.onclick=()=>moveToMeasure(b);list.append(btn);
   out+='<g class="measure" id="bar'+b+'"><rect class="wash" x="'+fmt(x)+'" y="1" width="'+fmt(mw)+'" height="'+fmt(h-2)+'" rx="'+fmt(.66*sp)+'"/>';
   out+=lines(x,x+mw)+column(x,i===0?.85:1.25);
   out+='<text class="num" x="'+fmt(x+sp*.76)+'" y="'+fmt(cap*.82)+'" '+styleText+'>'+b+'</text>';
   const numWidth=clamp(cap*.655,11,16)*String(b).length*.64+sp*1.65;
   for(const [t,ch] of entry[0]){
     const cx=t===0?x+numWidth:xAt(b,t)-.48*sp;
     out+='<text class="chord" x="'+fmt(cx)+'" y="'+fmt(cap*.82)+'" '+styleText+'>'+ch+'</text>';
   }
   for(let handIdx=0;handIdx<2;handIdx++){
     const side=COLORS[handIdx],y=top+handIdx*gap*sp;
     const [hits,beams]=entry[1+handIdx];
     out+='<g class="notes '+side+(hand!=='B'&&hand!==side?' disabled':'')+'">';
     for(const [t,d,id,form] of hits){
       const px=id<0&&d===METER?x+mw/2:xAt(b,t);
       const attrs=id<0?'class="symbol rest"':'class="symbol" data-hit="'+id+'"';
       out+='<g '+attrs+' transform="'+translate(px,y)+' scale('+k+')"><use href="#form'+form+'"/></g>';
     }
     for(const [idx,poly] of beams){
       const pts=poly.map(([di,dx,dy])=>fmt(xAt(b,hits[di+idx][0])+dx*k)+','+fmt(y+dy*k)).join(' ');
       out+='<polygon class="symbol" points="'+pts+'"/>';
     }
     out+='</g>';
   }
   out+='</g>';
 }
 if(first+count-1===LENGTH)out+=column(w-edge-sp*.54,1.1);
 out+=column(w-edge,first+count-1===LENGTH?3.2:1.25);
 sheet.setAttribute('viewBox','0 0 '+w+' '+h);
 sheet.innerHTML=out;targets.replaceChildren(list);
 activeGlyphs=[];selectedMeasure=null;
 view.notes=Array.from(sheet.querySelectorAll('[data-hit]'),el=>[el,events[+el.getAttribute('data-hit')]]);
 view.hand=hand;staffPage=view;
}
function drawStaff(bar,focus,count){
 if(staffW<50||staffH<50)return;
 const v=staffLayout(staffW,staffH,bar,left/METER+1,right/METER);
 if(!staffPage||staffPage.w!==v.w||staffPage.h!==v.h||staffPage.first!==v.first||staffPage.count!==v.count||staffPage.hand!==hand)buildScore(v);
 if(selectedMeasure!==bar){
   if(selectedMeasure)$('bar'+selectedMeasure)?.classList.remove('current');
   $('bar'+bar).classList.add('current');
   for(const btn of targets.children){
     if(+btn.dataset.bar===bar)btn.setAttribute('aria-current','true');else btn.removeAttribute('aria-current');
   }
   selectedMeasure=bar;
 }
 const lit=[];
 if(!count&&!resting)for(const [el,e] of staffPage.notes){
   if(allow(e)&&e.q<=focus+.000001&&e.q+e.r>focus+.000001)lit.push(el);
 }
 for(const el of activeGlyphs)if(!lit.includes(el))el.classList.remove('sounding');
 for(const el of lit)if(!activeGlyphs.includes(el))el.classList.add('sounding');
 activeGlyphs=lit;
 const dx=v.xAt(bar,focus-(bar-1)*METER)-v.sp*.91;
 staffCursor.hidden=resting||count;
 if(!staffCursor.hidden)staffCursor.style.transform='translateX('+fmt(dx)+'px)';
}
const settings=$('options');
function closeSettings(){
 if(typeof settings.close==='function')settings.close();
 else settings.removeAttribute('open');
}
$('more').onclick=()=>{
 write('selectionError','');
 if(typeof settings.showModal==='function')settings.showModal();
 else settings.setAttribute('open','');
 settings.scrollTop=0;
};
$('closeOpts').onclick=closeSettings;
$('jump').addEventListener('click',closeSettings);
settings.addEventListener('click',e=>{
 if(e.target!==settings)return;
 const box=settings.getBoundingClientRect();
 if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)closeSettings();
});
$('focusMode').onclick=()=>{
 const on=document.body.classList.toggle('focused');
 $('focusMode').setAttribute('aria-pressed',String(on));
 $('focusMode').querySelector('span').textContent=on?'恢复':'专注';
 $('focusMode').title=on?'恢复键位表和下方选项':'收起键位表和下方选项，扩大落键区';
 $('focusMode').querySelector('path').setAttribute('d',on?'M2 7H7V2M13 2V7H18M18 13H13V18M7 18V13H2':'M2 7V2H7M13 2H18V7M18 13V18H13M7 18H2V13');
 requestLayout();
};
$('lookahead').onchange=()=>redraw();

