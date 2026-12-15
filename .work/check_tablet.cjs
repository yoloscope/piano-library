// Pure musical timeline and drawing-coordinate tests. No browser/DOM automation.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm');
const file=fs.readFileSync(path.join(__dirname,'..','巴拉莱卡-跟弹练习.html'),'utf8');
const score=JSON.parse(file.match(/const score=(.*?), bank=/)[1]);
const events=score.notes.map(([q,d,r,side,notes,fingers,art,g])=>({q,d,r,side,notes,fingers,art,g}));
const body=(a,b)=>file.slice(file.indexOf(a),file.indexOf(b,file.indexOf(a)+1));
const state={events,Math,score,hand:'B',clamp:(x,l,h)=>Math.min(h,Math.max(l,x))};
vm.createContext(state);
vm.runInContext('const allow=e=>hand==="B"||e.side===hand;\n'+body('function staffLayout(','const fmt=')+body('function rollGeometry(','function drawRules('),state);
const {staffLayout,rollGeometry,inView}=state;
let systems=0,previews=0,rows=0;
for(const [w,h] of [[298,102],[357,108],[376,120],[574,137],[700,150],[746,147],[798,170],[994,116],[994,190],[1150,136],[1336,148],[1650,190]]){
 for(const [lo,hi] of [[1,109],[1,8],[9,12],[31,32],[57,57],[57,64],[105,109],[109,109]]){
   for(let cur=lo;cur<=hi;cur++){
      const v=staffLayout(w,h,cur,lo,hi);
      assert(v.first>=lo&&v.first<=cur&&v.first+v.count-1>=cur&&v.first+v.count-1<=hi);
      assert(v.sp>4.5&&v.mw>130);
      assert(v.top-1.34*v.sp>v.cap&&v.top+13.34*v.sp<h);
      for(let i=0;i<v.count;i++){
         const x=v.start+i*v.mw;
         assert(v.xAt(v.first+i,0)-1.7*v.sp>x);
         assert(v.xAt(v.first+i,3.5)+1.1*v.sp<x+v.mw);
         assert(v.xAt(v.first+i,4)-v.sp*.91<x+v.mw);
         assert(Math.abs(v.xAt(v.first+i,1.5)-v.xAt(v.first+i,1)-v.unit*.5)<1e-6);
      }
      systems++;
   }
 }
}
for(const W of [310,378,690,746,798,994,1150,1336,1600]){
 for(const H of [118,149,200,236,304,352,492,517,603,752,896,1340]){
   for(const manual of [0,1,2,3,4,5,6,8,10,12]){
     const geo=rollGeometry(W,H,manual);
     assert(geo.hit>0&&geo.keyH>0&&geo.auto>=1&&geo.bars>=1);
     assert.equal(geo.distance(0),0);
     assert(Math.abs(geo.distance(geo.horizon)-geo.hit)<1e-6);
     if(!manual&&geo.auto>1)assert(geo.hit-geo.distance(geo.horizon-1)>=17.999);
     for(let dt=0;dt<geo.horizon;dt+=.125){
        assert(Number.isFinite(geo.distance(dt)));
        assert(geo.distance(dt+.125)>geo.distance(dt));
        if(dt<=1.8)assert(Math.abs(geo.distance(dt+.125)-geo.distance(dt)-geo.distance(.125))<1e-6);
     }
     previews++;
   }
 }
}
for(const [lo,hi] of [[1,109],[1,8],[8,8],[9,12],[16,18],[31,32],[57,57],[57,64],[105,109],[109,109]]){
 const left=4*(lo-1),right=hi*4,len=right-left;
 for(const loop of [true,false])for(const hand of ['B','R','L']){
  state.hand=hand;
  for(const horizon of [4,16,28,48]){
   const expected=events.filter(e=>e.q>=left&&e.q<right&&(hand==='B'||e.side===hand));
   for(const q of [left-4.03,left-1.5,left,left+.012,left+.47,left+1,left+1.5,left+2.8,right-1.5,right-.11]){
     const visible=inView(q,horizon,left,right,loop,left);
     const data=[];
     for(let lap=0;lap===0||loop&&left+lap*len<q+horizon;lap++){
       for(const e of expected){
         const at=e.q+len*lap;
         if(at<q+horizon&&at+e.r>q+.000001)data.push([e,at]);
       }
     }
     assert.equal(visible.length,data.length);
     for(let i=0;i<data.length;i++){
       assert.equal(visible[i][0],data[i][0]);
       assert.equal(visible[i][1],data[i][1]);
     }
     rows++;
   }
   if(hi>lo){
     const resume=left+4;
     assert(inView(resume-3.8,horizon,left,right,loop,resume).every(([e,at])=>at>=resume));
   }
  }
 }
}
let hits=0,pitches=0,beats=0;
for(const [b,[ch,...parts]] of score.staff.bars.entries()){
 assert(ch.length>0);
 for(const [side,[items,beams]] of parts.entries()){
   let cursor=0;
   for(const [pos,d,i,shape] of items){
     assert.equal(pos,cursor);cursor+=d;
     const noteheads=score.staff.forms[shape].filter(([code,x,y])=>code==='E0A4'||code==='E0A3');
     if(i<0){assert.equal(noteheads.length,0);continue}
     const e=events[i];
     assert.equal(e.q,b*4+pos);assert.equal(e.d,d);assert.equal(e.side,'RL'[side]);
     assert.equal(e.notes.length,noteheads.length);
     hits++;pitches+=e.notes.length;
   }
   assert.equal(cursor,4);beats+=cursor;
   for(const [i] of beams){
     assert.equal(items[i][1],.5);assert.equal(items[i+1][1],.5);
     assert.deepEqual(events[items[i][2]].notes,events[items[i+1][2]].notes);
     assert.deepEqual(events[items[i][2]].fingers,events[items[i+1][2]].fingers);
   }
 }
}
assert.equal(hits,449);assert.equal(pitches,755);assert.equal(beats,872);
console.log({systems,previews,rows,hits,pitches,beats});
