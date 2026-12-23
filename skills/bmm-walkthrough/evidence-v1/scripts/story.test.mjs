// Only synthetic records. A browser simulation cannot establish audience comprehension.
import test from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync,spawnSync,spawn} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {mkdtempSync,readFileSync,writeFileSync,rmSync,readdirSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {createHash} from 'node:crypto';
import {once} from 'node:events';
import {setTimeout as delay} from 'node:timers/promises';
import {bind,beforePacket} from './story.mjs';
import {preflight,assess} from './gate.mjs';
import {openViewer} from './view.mjs';
const gate=fileURLToPath(new URL('./gate.mjs',import.meta.url));
const plan=()=>({
  mode:'story',softwareDemo:false,maker:'synthetic-creator',surface:'portrait at phone size',
  problem:'lost keys',humanRole:'ties a tag',otherRoles:'a friend cuts the tag',result:'marked keys',
  story:{cut:'v05',takeaway:'a tag makes keys stand out',wrongReading:'bought new keys',
    opening:'two plain keys',payoff:'marked key found',correction:'hand attaching tag',roughMuted:true,roughMatched:true,
    roughObservation:'hand ties tag before key is picked',sources:[{beat:'tie',kind:'observed',evidence:'shot 2'}]},
  shots:[{before:'two keys',input:'tie tag',outcome:'one marked key',start:0,action:0.1,readable:0.2,holdTo:1.2,shortHoldReason:'one clear tag'}]
});
const reading='The owner tied on a tag to find the key. A friend cut it.';
const report=()=>({reviewer:'viewer-a',method:'playback',freshContext:true,onlyMutedClip:true,
  firstResponseSaved:true,firstRetelling:reading,problemSeen:'lost keys',actionSeen:'tie tag',resultSeen:'key marked',
  rolesSeen:'owner ties and friend cuts',uncertainty:'no timing claim',proofAt:0.8,comparison:'tag visible',actionMatches:true,
  outcomeMatches:true,rolesMatch:true,noInventedEffect:true,claimsChecked:true,mutedAtSpeed:true,destinationChecked:true,
  privacyChecked:true,takeawayMatches:true,wrongReadingRuledOut:true});
function setup(t){
  const root=mkdtempSync(join(tmpdir(),'unit-'));
  t.after(()=>rmSync(root,{recursive:true,force:true}));
  const save=(f,obj)=>writeFileSync(join(root,f),typeof obj==='string'?obj:JSON.stringify(obj));
  save('brief-v01.md','Private fixture. DO-NOT-LEAK.');
  const p=bind(plan(),join(root,'brief-v01.md'));
  return {root,save,p};
}
test('bind the exact current brief and meaningful cut, permit no stale draft',t=>{
  const {root,p,save}=setup(t);
  save('copy.md','superseded copy');
  assert.throws(()=>bind(plan(),join(root,'copy.md')),/numbered brief/);
  const before=preflight(p);
  p.story.cut='v06';assert.notEqual(preflight(p),before);
  save('brief-v01.md','different story');assert.throws(()=>preflight(p),/Brief changed/);
  save('brief-v02.md','newer draft');assert.throws(()=>bind(plan(),join(root,'brief-v01.md')),/Stale brief/);
});
test('no fake software fields on stories and no reduced preflight for mixed Reels',t=>{
  const {p}=setup(t);assert.ok(preflight(p));
  assert.throws(()=>preflight({...p,mode:'reel'}),/product/);
  for(const patch of [{softwareDemo:true},{appRole:'saves'},{targetBuild:'42'},{softwareDemo:null}])
    assert.throws(()=>preflight({...p,...patch}),/full reel/);
});
test('early planning is possible, but rough reading, role, proof, source labels and holds matter',t=>{
  const {p}=setup(t);
  for(const field of ['takeaway','opening','payoff','correction','wrongReading','cut'])
    assert.throws(()=>preflight({...p,story:{...p.story,[field]:''}}));
  assert.throws(()=>preflight({...p,otherRoles:'unknown'}));
  const source=p.story.sources[0];
  for(const kind of ['reconstructed','illustrated']){
    source.kind=kind;source.visibleLabel='';assert.throws(()=>preflight(p),/visibleLabel/);
    source.visibleLabel='illustration';assert.ok(preflight(p));
  }
  p.story.roughMatched=null;assert.throws(()=>beforePacket(p),/Unresolved/);
  p.story.roughMatched=false;assert.throws(()=>beforePacket(p),e=>e.verdict==='REVISE');
  p.story.roughMuted=false;assert.ok(preflight(p));assert.throws(()=>beforePacket(p),/rough middle/);
  delete p.shots[0].shortHoldReason;assert.throws(()=>preflight(p),/shortHoldReason/);
});
test('exposed viewer, stills, wrong destination or changed claim cannot approve a story',t=>{
  const {p}=setup(t),file={clip:'clip',picture:'picture',durationSeconds:3,width:1080,height:1920};
  const check=(r,plan=p)=>assess(plan,{plan:preflight(p),...file},file,{...report(),clip:file.clip,...r});
  assert.match(check({}),/internal only/);
  for(const bad of [{freshContext:false},{onlyMutedClip:false},{method:'frames',sampling:'every second'},
    {reviewer:p.maker},{destinationChecked:false},{proofAt:2},{takeawayMatches:null}])
    assert.throws(()=>check(bad),e=>!e.verdict);
  assert.throws(()=>check({}, {...p,result:'found different keys'}));
  for(const field of ['rolesMatch','noInventedEffect','takeawayMatches','wrongReadingRuledOut'])
    assert.throws(()=>check({[field]:false}),e=>e.verdict==='REVISE');
});
const post=(url,to,body,origin=new URL(url).origin)=>fetch(url+to,{method:'POST',
  headers:{Origin:origin,'Content-Type':'application/json'},body:JSON.stringify(body)});
test('a one-use local page rejects prior context, early answers, replay and unrelated requests',async()=>{
  const v=openViewer(Buffer.from('safe'),5,true,()=>assert.fail('cannot save'),3000);
  const url=await v.url, held=assert.rejects(v.done,/Prior context/);
  assert.equal(new URL(url).hostname,'127.0.0.1');
  assert.equal((await fetch(url+'film')).status,404);
  const page=await fetch(url);assert.match(page.headers.get('cache-control'),/no-store/);
  assert.doesNotMatch(await page.text(),/ChatGPT|Build Me Maybe|software|brief-v|\.mp4/);
  assert.equal((await fetch(url)).status,404);
  assert.equal((await fetch(url+'plan.json')).status,404);
  assert.equal((await post(url,'stop',{},'http://example.invalid')).status,404);
  assert.equal((await post(url,'answer',{text:reading})).status,409);
  assert.equal((await fetch(url+'film',{headers:{Range:'bytes=1-2'}})).status,206);
  assert.equal((await post(url,'ended',{width:360,height:640})).status,409);
  await post(url,'stop',{});await held;
});
test('offline Studio CLI binds a single isolated response to the exact picture, separate from audio and technical proof',async t=>{
  const {root,save,p}=setup(t);
  const cwd=root;
  const doGate=(args,status=0,input='')=>{
    const r=spawnSync(process.execPath,[gate,...args],{cwd,input,encoding:'utf8'});
    assert.equal(r.status,status,r.stdout+r.stderr);return status?r.stderr:JSON.parse(r.stdout)
  };
  const encode=(...args)=>execFileSync('ffmpeg',['-v','error','-nostdin',...args],{cwd});
  const master='master.mp4';
  encode('-f','lavfi','-i','color=navy:s=1080x1920:r=30:d=1.4','-f','lavfi','-i','sine=d=1.4',
    '-preset','ultrafast','-c:v','libx264','-c:a','aac','-metadata','title=DO-NOT-LEAK',master);
  save('raw.json',plan());save('plan.json',doGate(['bind','raw.json','brief-v01.md']));
  const packet=['packet','plan.json',master,'neutral','--privacy-checked'];
  save('plan.json',{...p,story:{...p.story,roughMuted:false}});
  assert.match(doGate(packet,2),/rough middle/);
  save('plan.json',p);
  const receipt=doGate(packet);save('receipt.json',receipt);
  const args=['plan.json',master,'neutral/clip.mp4','receipt.json'];
  const child=spawn(process.execPath,[gate,'view',...args,'viewer-a'],{cwd});
  t.after(()=>child.kill());
  let out='';child.stdout.on('data',b=>{out+=b});
  const exit=once(child,'exit');
  const url=String((await once(child.stderr,'data'))[0]).trim();
  const html=await (await fetch(url)).text();
  assert.doesNotMatch(html,/keys|DO-NOT-LEAK|master|v05|viewer-a|synthetic-creator/);
  const video=Buffer.from(await (await fetch(url+'film')).arrayBuffer());
  assert.equal(createHash('sha256').update(video).digest('hex'),receipt.clip);
  assert.deepEqual(readdirSync(join(root,'neutral')),['clip.mp4']);
  await delay(1420);
  assert.equal((await post(url,'ended',{width:360,height:640})).status,204);
  assert.equal((await post(url,'answer',{text:reading})).status,204);
  assert.equal((await exit)[0],0);
  const first=JSON.parse(out);
  const record={...report(),...first,clip:receipt.clip};
  const answer=JSON.parse(readFileSync(join(root,'first.json')));
  assert.equal(answer.verbatim,reading);assert.equal(answer.viewing.height,640);
  assert.match(doGate(['view',...args,'viewer-b'],2),/already recorded/);
  const tech=(file)=>save('technical.json',{method:'fixture result',status:'pass',
    artifact_sha256:createHash('sha256').update(readFileSync(join(root,file))).digest('hex')});
  const check=['check',...args,'review.json','--technical','technical.json'];
  tech(master);save('review.json',record);
  assert.equal(doGate(check).outcome,'ready_for_final_review');
  save('review.json',{...record,method:'frames'});
  assert.match(doGate(check,2),/relabel/);
  save('review.json',{...record,firstRetelling:reading.slice(0,12)});
  assert.match(doGate(check,2),/entire first/);
  save('review.json',{...record,wrongReadingRuledOut:false});
  assert.match(doGate(check,1),/REVISE.*wrongReadingRuledOut.*technical pass/);
  save('review.json',record);
  save('technical.json',{...JSON.parse(readFileSync(join(root,'technical.json'))),status:'fail'});
  assert.match(doGate(check,1),/REVISE.*Technical/);
  tech(master);
  encode('-i',master,'-an','-c:v','copy','remix.mp4');
  check[2]='remix.mp4';assert.match(doGate(check,2),/stale/);
  tech(check[2]);assert.equal(doGate(check).technical,'pass');
  save('brief-v02.md','revised meaning');assert.match(doGate(check,2),/Stale brief/);
});

test('Studio CLI refuses inherited or pasted playback and cannot promote a second paste',t=>{
  const {save,p,root}=setup(t);
  const run=(args,expected=0)=>{
    const r=spawnSync(process.execPath,[gate,...args],{cwd:root,input:reading,encoding:'utf8'});
    assert.equal(r.status,expected,r.stdout+r.stderr);
    return expected?r.stderr:JSON.parse(r.stdout);
  };
  // The isolation check must run before treating the purported playback as evidence.
  save('plan.json',p);
  save('receipt.json',{plan:preflight(p),clip:'placeholder',studio:true});
  const record=['record','plan.json','receipt.json'];
  const first=run([...record,'stranger']);
  save('review.json',{...report(),...first,reviewer:'stranger',clip:'placeholder'});
  const check=['check','plan.json','missing.mp4','neutral/clip.mp4','receipt.json','review.json'];
  assert.match(run(check,2),/HOLD.*Missing isolated playback/);
  assert.match(run([...record,'other','--playback'],2),/HOLD.*requires view/);
  save('plan.json',{...p,mode:'reel',story:undefined});
  assert.match(run(['preflight','plan.json'],2),/Attach the story/);
});

test('the neutral viewing page expires without a saved answer',async()=>{
  const v=openViewer(Buffer.from('safe'),1,false,()=>assert.fail('cannot save'),200);
  const closed=assert.rejects(v.done,/expired/);
  const page=await (await fetch(await v.url)).text();
  assert.match(page,/person do versus the software/);
  assert.doesNotMatch(page,/DO-NOT-LEAK|brief-v|viewer-a|\.mp4/);
  await closed;
});
