// Synthetic, local-only test records. No app, release, user, or viewer is implied.
import test from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync,spawnSync} from 'node:child_process';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {mkdtempSync,rmSync,readdirSync,readFileSync,writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {preflight,assess} from './gate.mjs';
import {makeCopy,checkCopy} from './blind.mjs';
const template=name=>JSON.parse(readFileSync(new URL('../references/'+name+'.json',import.meta.url)));
const plan=()=>({...template('plan'),maker:'maker-a',mode:'release',surface:'Help page',product:'Synthetic example',stage:'internal',targetBuild:'2.0',runningBuild:'2.0',checkedAt:'2026-01-01T10:00:00Z',buildSource:'sample build manifest',observedScreen:'about panel and new title',runtimeInspected:true,changeFrom:'1.0',deltaEvidence:'same fixture now shows Copy',availability:'internal test',permissionsConfirmed:true,safeSampleOnly:true,fixture:'disposable card',baseline:'saved original',reset:'discard sandbox',rehearsedEndToEnd:true,rehearsalMatched:true,rehearsalResult:'duplicate saved',rehearsalEvidence:'second card found on reopen',failureChecked:true,failureCase:'cancel',failureObserved:'one card remains',resetVerified:true,problem:'repeat work',result:'two saved cards',humanRole:'requests duplicate',appRole:'duplicates the card',shots:[{start:0,action:0.4,readable:0.8,holdTo:2.4,before:'one card',input:'press copy',focus:'copy, then count',movement:'fixed shot',outcome:'two cards',recovery:'delete duplicate'}]});
const media={width:1200,height:800,clip:'synthetic-clip',picture:'synthetic-picture',durationSeconds:3};
const report=()=>({...template('review'),clip:media.clip,reviewer:'review-b',method:'playback',freshContext:true,onlyMutedClip:true,firstResponseSaved:true,firstRetelling:'A copy appears',problemSeen:'reuse one card',actionSeen:'select Copy',resultSeen:'two cards',humanVsApp:'user requests, app copies',uncertainty:'no speed claim',proofAt:1,comparison:'same source and second item',actionMatches:true,outcomeMatches:true,rolesMatch:true,noInventedEffect:true,claimsChecked:true,mutedAtSpeed:true,destinationChecked:true,privacyChecked:true,buildRechecked:true});
const sample=plan(),receipt={plan:preflight(sample),...media};
const judge=(r={},p=sample)=>assess(p,receipt,media,{...report(),...r});
test('empty forms fail; a complete release record stops at internal review',()=>{assert.throws(()=>preflight(template('plan')));assert.throws(()=>assess(sample,receipt,media,template('review')));assert.match(judge(),/internal only/)});
test('discovery requires running target, environment, public and release evidence',()=>{for(const patch of [{runningBuild:'1.0'},{buildSource:'unknown'},{runtimeInspected:false},{stage:'public'},{deltaEvidence:''},{availability:''},{checkedAt:'not a date'}])assert.throws(()=>preflight({...plan(),...patch}));});
test('rehearsal cannot skip safety, failure or reset',()=>{for(const k of ['permissionsConfirmed','rehearsedEndToEnd','safeSampleOnly','rehearsalMatched','failureChecked','resetVerified'])assert.throws(()=>preflight({...plan(),[k]:false}));});
test('every action needs a target, consequence and honest timing',()=>{for(const patch of [{focus:''},{outcome:''},{action:1},{holdTo:0.9},{readable:null}]){const p=plan();Object.assign(p.shots[0],patch);assert.throws(()=>preflight(p))}});
test('reject wrong viewer, prompted review, mismatch and failed destination',()=>{for(const patch of [{reviewer:' Maker-A '},{onlyMutedClip:false},{resultSeen:''},{claimsChecked:false},{proofAt:4},{proofAt:0.1},{noInventedEffect:false},{outcomeMatches:false},{freshContext:false},{destinationChecked:false},{privacyChecked:false}])assert.throws(()=>judge(patch));});
test('stills alone never pass; real additional independent playback can',()=>{const frames={method:'frames',sampling:'one per second'};assert.throws(()=>judge(frames),/Frame evidence/);assert.throws(()=>judge({...frames,independentPlayback:true,playbackReviewer:'maker-a',playbackRetelling:'copy appears'}));assert.match(judge({...frames,independentPlayback:true,playbackReviewer:'viewer-c',playbackRetelling:'two copies now'}),/COMPLETE/)});
test('stale plan, stale clip and changed picture block handoff',()=>{assert.throws(()=>judge({}, {...sample,result:'different story'}));assert.throws(()=>judge({clip:'another-clip'}));assert.throws(()=>assess(sample,receipt,{...media,picture:'changed'},report()));});
test('release and tutorial not forced into Reel format; Reel must be portrait',()=>{for(const mode of ['tutorial','reel']){const p=mode==='tutorial'?{...plan(),mode}:{...plan(),mode,changeFrom:'',deltaEvidence:'',availability:''};const a={...receipt,plan:preflight(p)};if(mode==='tutorial')assert.match(assess(p,a,media,report()),/COMPLETE/);else{assert.throws(()=>assess(p,a,media,report()));const portrait={...media,width:1080,height:1920};assert.match(assess(p,{...a,...portrait},portrait,report()),/COMPLETE/)}}});
test('real files: same decoded images, no audio or hints, no overwrite, mismatched footage rejected',()=>{
 const d=mkdtempSync(join(tmpdir(),'review-'));
 try{
  const make=(name,color)=>{const f=join(d,name+'.mp4');execFileSync('ffmpeg',['-v','error','-nostdin','-f','lavfi','-i',`color=c=${color}:s=320x180:d=3:r=30`,'-f','lavfi','-i','sine=frequency=500:duration=3','-metadata','title=Leaking answer','-metadata:s:v:0','handler_name=Leaking answer','-c:v','libx264','-c:a','aac',f]);return f};
  const m=make('source','navy'),other=make('other','red'),folder=join(d,'blind'),clip=join(folder,'clip.mp4');
  const copy=makeCopy(m,folder);assert.deepEqual(readdirSync(folder),['clip.mp4']);assert.equal(copy.width,320);
  const out=execFileSync('ffprobe',['-v','error','-show_format','-show_streams','-of','json',clip],{encoding:'utf8'});
  assert.equal(JSON.parse(out).streams.length,1);assert.doesNotMatch(out,/Leaking answer/);assert.throws(()=>makeCopy(m,folder));assert.throws(()=>checkCopy(other,clip));
  assert.match(assess(sample,{...copy,plan:preflight(sample)},checkCopy(m,clip),{...report(),clip:copy.clip}),/COMPLETE/);
  writeFileSync(join(folder,'brief.txt'),'Forbidden context');
  assert.throws(()=>checkCopy(m,clip),/Isolate clip/);
 } finally{rmSync(d,{recursive:true,force:true})}
});

test('tutorials require a real baseline, delta and availability on the named channel',()=>{
  for(const key of ['changeFrom','deltaEvidence','availability','stage'])
    assert.throws(()=>preflight({...plan(),mode:'tutorial',[key]:''}),new RegExp(key));
  assert.throws(()=>preflight({...plan(),mode:'tutorial',stage:'public'}),/publicEvidence/);
});
test('missing observations hold while a known mismatch requires revision',()=>{
  const hold=e=>!e.verdict && /incomplete|viewing|Frame evidence/.test(e.message);
  for(const r of [{outcomeMatches:null},{firstResponseSaved:false},{freshContext:false},
    {method:'frames',sampling:'every second'}])assert.throws(()=>judge(r),hold);
  for(const key of ['actionMatches','outcomeMatches','rolesMatch','noInventedEffect'])
    assert.throws(()=>judge({[key]:false,method:'frames',proofAt:null}),e=>e.verdict==='REVISE');
});
test('an unmodified clip cannot carry approval to a new build or a shorter hold',()=>{
  assert.throws(()=>judge({}, {...sample,targetBuild:'2.1',runningBuild:'2.1'}),/Changed plan or build/);
  const p=plan(); p.shots[0].holdTo=2.3;
  assert.throws(()=>judge({},p),/Changed plan or build/);
});

// Offline CLI fixtures only. No human response, runtime observation or release authority.
const gate=fileURLToPath(new URL('./gate.mjs',import.meta.url));
function fixture(p,make,run){
  const d=mkdtempSync(join(tmpdir(),'evidence-'));
  try{
    const write=(name,obj)=>writeFileSync(join(d,name),JSON.stringify(obj));
    const call=(args,status=0,input='')=>{
      const s=spawnSync(process.execPath,[gate,...args],{cwd:d,input,encoding:'utf8'});
      assert.equal(s.status,status,s.stdout+s.stderr);
      return status?s.stderr:JSON.parse(s.stdout);
    };
    const master=join(d,'movie.mp4');
    make(master);
    write('plan.json',p);
    const packet=call(['packet','plan.json','movie.mp4','neutral','--privacy-checked']);
    write('receipt.json',packet);
    const record=['record','plan.json','receipt.json','review-b'];
    const check=['check','plan.json','movie.mp4','neutral/clip.mp4','receipt.json','review.json'];
    const tech={method:'synthetic file identity fixture',status:'pass',
      artifact_sha256:createHash('sha256').update(readFileSync(master)).digest('hex')};
    write('technical.json',tech);
    run({d,write,call,packet,record,check,tech,final:[...check,'--technical','technical.json']});
  } finally { rmSync(d,{recursive:true,force:true}); }
}
test('CLI keeps the unedited first answer, requires the exact export receipt and holds stale evidence',()=>{
  fixture(sample,master=>execFileSync('ffmpeg',['-v','error','-nostdin','-f','lavfi','-i',
    'testsrc2=size=320x180:rate=10:duration=3','-c:v','libx264',master]),
    ({d,write,call,packet,record,check,tech,final})=>{
      const raw='A copy appears.\nI cannot measure the speed.\n';
      const saved=call(record,0,raw);
      assert.equal(JSON.parse(readFileSync(join(d,'first.json'))).verbatim,raw);
      assert.match(call(record,2,'New answer'),/HOLD.*EEXIST/);
      const r={...report(),...saved,clip:packet.clip};
      write('review.json',r);
      assert.match(call(check,2),/HOLD.*missing/);
      assert.equal(call(final).outcome,'ready_for_final_review');
      write('technical.json',{...tech,artifact_sha256:'wrong file'});
      assert.match(call(final,2),/HOLD.*stale/);
      write('technical.json',{...tech,status:'fail'});
      assert.match(call(final,1),/REVISE.*Technical/);
      write('technical.json',tech);
      write('review.json',{...r,firstRetelling:'A new answer'});
      assert.match(call(final,2),/HOLD.*verbatim/);
      const frames={...r,method:'frames',sampling:'every second'};
      write('review.json',frames);
      assert.match(call(final,2),/HOLD.*Frame evidence/);
      const extra=['record','plan.json','receipt.json','review-c','--playback'];
      const next=call(extra,0,'A second card appears.');
      write('review.json',{...frames,...next,independentPlayback:true,playbackReviewer:'review-c',
        playbackRetelling:'A second card appears.'});
      assert.equal(call(final).outcome,'ready_for_final_review');
      write('plan.json',{...sample,targetBuild:'3.0',runningBuild:'3.0'});
      assert.match(call(final,2),/HOLD.*Changed plan or build/);
    });
});

// Small 5 x 7 glyphs keep the pictured result legible even on FFmpeg builds without drawtext.
function draftMovie(master){
  const glyphs={S:[15,16,16,14,1,1,30],A:[14,17,17,31,17,17,17],V:[17,17,17,17,17,10,4],
    E:[31,16,16,30,16,16,31],D:[30,17,17,17,17,17,30],R:[30,17,17,30,20,18,17],
    F:[31,16,16,30,16,16,16],T:[31,4,4,4,4,4,4]};
  const frame=text=>{
    const b=Buffer.alloc(100*50,25);
    [...text].forEach((c,i)=>glyphs[c]?.forEach((bits,y)=>{
      for(let x=0;x<5;x++)if(bits&(16>>x))b[(21+y)*100+50-3*text.length+i*6+x]=240;
    }));
    return b;
  };
  const before=frame('SAVE DRAFT'),after=frame('SAVED AS DRAFT');
  execFileSync('ffmpeg',['-v','error','-nostdin','-f','rawvideo','-pixel_format','gray','-video_size','100x50',
    '-framerate','10','-i','pipe:0','-vf','scale=600:300:flags=neighbor','-pix_fmt','yuv420p','-c:v','libx264',master],
    {input:Buffer.concat([...Array(8).fill(before),...Array(22).fill(after)])});
}
test('CLI rejects sent when the picture says saved as draft, even with a matching technical receipt',()=>{
  const p={...plan(),problem:'save unfinished message',baseline:'unsaved message',result:'saved as draft',
    deltaEvidence:'Save draft is available',humanRole:'click Save draft',appRole:'store draft locally',
    rehearsalResult:'saved as draft',rehearsalEvidence:'reopened in Drafts',failureObserved:'no draft created',
    shots:[{...sample.shots[0],before:'unsaved message',input:'Save draft',focus:'draft status',
      outcome:'saved as draft',recovery:'discard draft'}]};
  fixture(p,draftMovie,({call,write,packet,record,final})=>{
    const first=call(record,0,'The message was sent. I saw the status change at 1 second.');
    write('review.json',{...report(),...first,clip:packet.clip,firstRetelling:'The message was sent.',
      problemSeen:'save unfinished message',actionSeen:'press save',resultSeen:'sent',humanVsApp:'app sends message',
      comparison:'The status says saved as draft. The viewer inferred delivery.',outcomeMatches:false,
      rolesMatch:false,noInventedEffect:false});
    assert.match(call(final,1),/^REVISE: Viewer mismatch: outcomeMatches.*technical pass/);
  });
});
