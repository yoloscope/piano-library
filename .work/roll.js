function roundBox(x,y,w,h,r,fill){
 if(w<=0||h<=0)return;
 r=Math.max(0,Math.min(w/2,h/2,r));ctx.beginPath();
 if(ctx.roundRect)ctx.roundRect(x,y,w,h,r);
 else{
   ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);
   ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath();
 }
 ctx.fillStyle=fill;ctx.fill();
}
function textAt(x,y,s,size,fill,weight=600,bound=9999){
 ctx.font=weight+' '+size+'px "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif';
 ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=fill;ctx.fillText(s,x,y,bound);
}
function disc(x,y,r,fill){
 ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill();
}
let sizing=0;
function requestLayout(){
 if(!sizing)sizing=requestAnimationFrame(()=>{sizing=0;sizeCanvas()});
}
function sizeCanvas(){
 const rect=canvas.getBoundingClientRect(),sr=sheet.getBoundingClientRect();
 const ratio=clamp(window.devicePixelRatio||1,1,Math.min(3,3900/Math.max(1,rect.width,rect.height)));
 pngW=rect.width;pngH=rect.height;staffW=sr.width;staffH=sr.height;
 const w=Math.round(pngW*ratio),h=Math.round(pngH*ratio);
 if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
 ctx.setTransform(w/Math.max(1,pngW),0,0,h/Math.max(1,pngH),0,0);
 redraw();
}
let keyViewport;
function visibleKeys(W){
 const name=[left,right,hand,W<950,W<700].join('/');
 if(keyViewport?.name===name)return keyViewport;
 const used=new Set(events.filter(e=>e.q>=left&&e.q<right&&allow(e)).flatMap(e=>e.notes));
 if(!used.size)for(const e of events)for(const n of e.notes)used.add(n);
 let low=Math.min(...used),high=Math.max(...used);
 const mid=(low+high)/2,span=Math.max(18,high-low+4);
 // Use a stable middle C when moving between the hand drills. The first
 // measure on phones can use the smaller keyboard from the printed guide.
 if(score.meta?.keyboard){
   [low,high]=score.meta.keyboard;
   if(W<700&&left===0&&right===METER&&Math.max(...used)<=76)high=76;
 }
 else if(!doubleTime&&W>=950){low=48;high=79}
 else{low=Math.max(21,Math.floor(mid-span/2));high=Math.min(108,Math.ceil(mid+span/2))}
 while(black(low))low--;
 while(black(high))high++;
 const keys=Array.from({length:high-low+1},(_,i)=>low+i).filter(n=>!black(n));
 return keyViewport={name,keys,used};
}
const beamed=new Set();
for(const [,upper,lower] of score.staff.bars)for(const [items,beams] of [upper,lower]){
 for(const [i] of beams)for(const j of [i,i+1])beamed.add(events[items[j][2]]);
}
const activeByHand=()=>events.some(e=>e.q>=left&&e.q<right&&allow(e));
function rollGeometry(W,H,manual){
 const gutter=Math.round(clamp(W*.053,30,54));
 const keyH=Math.round(Math.min(H*.44,Math.max(63,Math.min(H*.335,clamp(W*.136,92,142)))));
 const hit=H-keyH;
 const auto=Math.max(1,Math.floor(hit/(doubleTime?141:86)));
 const bars=manual||auto;
 const horizon=METER*bars,unit=hit/horizon;
 // Preserve the exact time of every impact. On dense screens the last two
 // beats play at a constant, more generous scale. From beat 2 to beat 6
 // gradually transition to the overview, without a speed discontinuity.
 const minFar=Math.min(18,unit*.86);
 const near=horizon<8?unit:Math.max(unit,Math.min(doubleTime?56:34,unit*2.8,unit+(unit-minFar)*(horizon-4)/4));
 const far=(hit-4*near)/Math.max(1,horizon-4);
 const distance=t=>horizon<8||t<=2?t*near:t>=6?hit-(horizon-t)*far:t*near-(near-far)*(t-2)*(t-2)/8;
 return {gutter,keyH,hit,auto,bars,horizon,unit,distance};
}
function repeats(q,horizon,l,h,loop){
 const span=h-l,top=q+horizon;
 const laps=loop?Math.max(0,Math.floor((top-l)/span)):0;
 return Array.from({length:laps+1},(_,i)=>i*span);
}
function inView(q,horizon,l,h,loop,from){
 const sequence=[];
 for(const shift of repeats(q,horizon,l,h,loop)){
   const start=Math.max(shift?l:from,l,q-shift-widest),stop=Math.min(h,q+horizon-shift);
   for(const e of events){
     if(e.q>=stop)break;
     if(e.q<start||!allow(e)||e.q+shift+e.r<=q+.000001)continue;
     sequence.push([e,e.q+shift]);
   }
 }
 return sequence;
}
function drawRules(q,geo,W,loop,count){
 const {hit,gutter,horizon,distance}=geo,span=right-left;
 const pre=count?origin:left;
 ctx.fillStyle='#0b1b2d';ctx.fillRect(0,0,gutter,hit);
 const guide=(y,down,repeat)=>{
   ctx.fillStyle=repeat?'#55b6b5':down?'#62819f':'#304861';
   ctx.fillRect(gutter,y-(down?1:0),W-gutter,down?1.65:.82);
   if(down)return;
   ctx.fillStyle='#425e7d';ctx.fillRect(gutter-6,y,6,1);
 };
 for(let t=Math.ceil(q-.000001);t<=q+horizon;t++){
   if(t<pre&&!count)continue;
   if(t>right&&!loop)break;
   const down=t%METER===0,y=hit-distance(t-q),repeat=t>=right&&(t-left)%span===0&&loop;
   const unit=distance(t-q+1)-distance(t-q);
   const b=1+Math.floor((t>=right&&loop?left+(t-left)%span:t)/METER);
   guide(y,down,repeat);
   if(t<pre){
     if(unit>=13&&y>12)textAt(gutter*.5,y-Math.min(unit/2,13),String(Math.ceil(pre-t)),11,'#adc9e5',650);
     continue;
   }
   if(down&&(t<right||loop)&&y>=8){
     const fs=clamp(gutter*.33,11,15),cy=y-Math.min(13,unit*1.42);
     const badge=Math.min(21,unit*3.16);
     if(cy<4||badge<8)continue;
     if(repeat){
       roundBox(2,cy-badge/2,gutter-4,badge,5,'#21494f');
       textAt(gutter/2,cy,'↺'+b,Math.min(fs,badge*.75),'#90f4e6',700,gutter-6);
     }else{
       textAt(gutter/2,cy,String(b),Math.min(fs,badge*.78),'#c5d9ee',650,gutter-4);
     }
   }
 }
 if(!loop&&q<right&&q+horizon>right){
   const y=hit-distance(right-q);
   ctx.fillStyle='#0816278a';ctx.fillRect(gutter,0,W-gutter,y);
   if(y>23)textAt((W+gutter)/2,y-14,right===TOTAL?'全曲结束':'本段结束',12,'#91abc5',500);
 }
}
function fallingTile(x,delta,u,geo,e,i,labels){
 const {distance,hit}=geo,base=distance(Math.max(0,delta));
 const y=hit-base,remain=clamp(1+delta/e.r,0,1);
 const m=e.notes[i],f=e.fingers[i],fg=ink[e.side],c=colors[e.side],isB=black(m);
 const w=u*(isB?.64:.79);
 // A note meets the key at its exact onset. Short strokes have a label area;
 // their sounding time and the keyboard lights always use the score release.
 const short=e.d<.75,span=t=>distance(Math.max(delta,0)+t)-base;
 const unit=span(1);
 const height=remain*Math.min(span(e.d)-.9,Math.max(Math.min(short?18:21,unit*(short?.452:.864)),span(e.r)));
 const h=Math.max(.9,height);
 if(y<=0)return;
 roundBox(x-w/2,y-h,w,h,Math.min(6,w*.17,h*.26),c);
 if(h<4.6||w<9)return;
 const cy=y-Math.min(h/2,15);
 if(w>=32&&h>=12.8){
    const r=Math.min(10,h*.399,w*.173),cx=x-w/2+r+Math.min(w*.073,3);
    disc(cx,cy,r,fg);textAt(cx,cy-.2,String(f),Math.min(15,r*1.57),'white',700);
    const a=cx+r+1.55,b=x+w/2-1.8;
    textAt((a+b)/2,cy-.15,label(m,barOf(e.q)),Math.min(17,h*.72,w*.304),fg,700,b-a);
 }else if(w>=21&&h>=26){
    textAt(x,y-h+7.6,String(f),12,fg,700);textAt(x,y-7,label(m,barOf(e.q)),Math.min(12,w*.39),fg,650,w-1);
 }else if(w>=27&&h>=9.7){
    textAt(x,cy-.05,f+' '+label(m,barOf(e.q)),Math.min(h*.9,12.5),fg,720,w-2);
 }else if(h<9.7&&short&&delta>=0&&w>=23&&unit>=10.2&&!doubleTime){
    // Keep both finger numbers inside a pair of distant eighth notes.
    // Draw them after the bars so the adjacent stroke cannot hide a digit.
    const second=e.q%1!==0,paired=!doubleTime&&beamed.has(e);
    const r=clamp(unit*.423,4.7,6);
    let cx=x,my=cy;
    if(paired){
       const start=delta-(second?.5:0),lo=hit-distance(start),hi=hit-distance(start+1)+.9;
       cx=x+(second?1:-1)*Math.min(w*.26,r+.75);
       my=second?Math.min((lo+hi)/2,hi+r):Math.max((lo+hi)/2,lo-r);
    }
    labels.push([cx,my,r,fg,f]);
 }else{
    if(h>=6.1)textAt(x,cy-.1,String(f),Math.min(15,h*.99,w*.78),fg,700);
 }
}
function drawKeyboard(q,count){
 const W=pngW,H=pngH;
 if(W<10||H<10)return;
 const {keys,used}=visibleKeys(W);
 const geo=rollGeometry(W,H,+$('lookahead').value);
 const {gutter,keyH,hit,unit,horizon,auto}=geo;
 write('autoBars',W<530?'预看 '+auto:'自动 · '+auto+' 小节');
 const u=(W-gutter)/keys.length,blackW=u*.59,bh=keyH*.54;
 const centers={};
 keys.forEach((m,k)=>{centers[m]=gutter+u*(k+.5);if(black(m+1)&&k+1<keys.length)centers[m+1]=gutter+u*(k+1)});
 const field=ctx.createLinearGradient(0,0,0,hit);
 field.addColorStop(0,'#0a182a');field.addColorStop(1,'#162b46');ctx.fillStyle=field;ctx.fillRect(0,0,W,H);
 for(const [j,m] of keys.entries()){
   const x=gutter+u*j;ctx.fillStyle=m===60?'#83acc827':j%2?'#bcd7ee06':'#00000000';ctx.fillRect(x,0,u,hit);
   ctx.fillStyle=m%12===0?'#365069':'#263b55';ctx.fillRect(x,0,1,hit);
 }
 const loop=$('loop').checked&&!resting;
 drawRules(q,geo,W,loop,count);
 const lit=new Map(),triggered=[],labels=[];
 const near=resting?[]:inView(q,horizon,left,right,loop,count?origin:left);
 ctx.save();ctx.beginPath();ctx.rect(gutter,0,W-gutter,hit);ctx.clip();
 for(const [e,at] of near){
   for(const [i,m] of e.notes.entries()){
     const x=centers[m],f=e.fingers[i];
     if(x==null)continue;
     if(at<=q+.000001&&at+e.r>q+.000001&&!resting&&!count){
       lit.set(m,{side:e.side,f});triggered.push((e.side==='R'?'右':'左')+label(m)+' · '+f+' 指');
     }
     fallingTile(x,at-q,u,geo,e,i,labels);
   }
 }
 for(const [x,y,r,fg,f] of labels){
   disc(x,y,r,fg);textAt(x,y,String(f),1.61*r,'white',700);
 }
 ctx.restore();
 ctx.fillStyle='#6e95b7';ctx.fillRect(0,hit-1.89,W,1.89);
 ctx.fillStyle='#122740';ctx.fillRect(0,hit,gutter,keyH);
 const atBar=clamp(1+Math.floor((count?origin:q)/METER),left/METER+1,right/METER);
 textAt(gutter/2,hit+keyH*.35,count?'预备':'小节',clamp(gutter*.28,10,13),'#a4c0de',550,gutter-3);
 textAt(gutter/2,hit+keyH*.59,count?String(clamp(Math.ceil(origin-q),1,METER)):String(atBar),clamp(keyH*.18,13,21),'#f1f7ff',700,gutter-5);
 for(const m of [...keys,...Object.keys(centers).map(Number).filter(black)]){
   const isB=black(m),x=centers[m],pressed=lit.get(m);
   const w=isB?blackW:u-Math.max(1.6,u*.033),h=isB?bh:keyH-2;
   const fg=pressed?ink[pressed.side]:isB?'#dfedff':'#2e455e';
   const grad=ctx.createLinearGradient(0,hit,0,hit+h);
   grad.addColorStop(0,isB?'#1d2b3d':'#c0cee1');grad.addColorStop(1,isB?'#06101a':'#fafcff');
   roundBox(x-w/2,hit-1,w,h+1,Math.min(5,w*.09),pressed?colors[pressed.side]:isB?'#040c13':'#839bb2');
   roundBox(x-w/2,hit,w,h-(isB?4:6),Math.min(5,w*.09),pressed?colors[pressed.side]:grad);
   if(!pressed&&isB){
     ctx.lineWidth=1;ctx.strokeStyle='#39516d';ctx.strokeRect(x-w/2+1,hit+2,w-2,h-8);
   }
   if(pressed){
     const radius=Math.min(h*(isB?.21:.117),w*.405,14);
     const cy=hit+h*(isB?.28:.65);
     disc(x,cy,radius,fg);textAt(x,cy-.1,String(pressed.f),radius*1.55,'white',700);
     ctx.fillStyle=colors[pressed.side];ctx.fillRect(x-w/2,hit-3,w,5);
   }
   if(!isB){
     const font=Math.min(18,w*.51,h*.154);
     textAt(x,hit+h*.843,label(m),font,fg,m===60||pressed?700:600,w-1.3);
     if(m===60&&!pressed&&w>=24)textAt(x,hit+h*.66,'中央',Math.min(13,w*.405,h*.15), '#124d73',650,w-1);
     if(m===60&&!pressed&&w<24)disc(x,hit+h*.66,2.6,'#19689a');
   }else if(used.has(m)){
      if(w>18)textAt(x,hit+h*.69,label(m),Math.min(15,w*.41,h*.25),fg,700,w-1.5);
      else textAt(x,hit+h*.675,label(m).slice(0,2),Math.min(12,w*.6),fg,700);
   }
 }
 const desc=triggered.join('，')||'等待下一组音';
 if(canvas.getAttribute('aria-label')!==desc)canvas.setAttribute('aria-label',desc);
}
