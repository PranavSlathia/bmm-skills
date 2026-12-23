// Checks supplied evidence and file identity, not the truth of an assertion or release permission.
import {createHash} from 'node:crypto';
import {existsSync,readFileSync,realpathSync,writeFileSync,createReadStream} from 'node:fs';
import {join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {bind,storyPlan,beforePacket,studio} from './story.mjs';
import {openViewer} from './view.mjs';
import {checkCopy,makeCopy} from './blind.mjs';
const check=(ok,msg)=>{if(!ok) throw Error(msg)};
const read=f=>JSON.parse(readFileSync(f,'utf8'));
const valid=t=>typeof t==='string' && t.trim().length>=2 && !/^(?:tbd|todo|to do|pending|none|unknown|unverified|n\/a|not tested|blocked|[.?-]+|<.*>)$/i.test(t.trim());
function need(o,keys){for(const k of keys.split(' '))check(valid(o?.[k]),'Missing evidence: '+k)}
const sec=t=>Number.isFinite(t)&&t>=0;
const key=o=>createHash('sha256').update(JSON.stringify(o)).digest('hex');
const id=v=>v.trim().toLowerCase();
export function preflight(p){
  if(p.mode==='story'||p.story)storyPlan(p,need);
  if(p.mode!=='story'){
    need(p,'maker mode surface product targetBuild runningBuild checkedAt buildSource observedScreen stage fixture reset baseline rehearsalResult rehearsalEvidence failureCase failureObserved problem result humanRole appRole');
    check(['reel','release','tutorial'].includes(p.mode),'Use reel, release or tutorial.');
    check(['local','internal','staging','beta','public'].includes(p.stage),'State the actual distribution stage.');
    check(p.targetBuild===p.runningBuild,'Wrong running build. Resolve before recording.');
    check(/^\d{4}-\d\d-\d\dT.*(?:Z|[+-]\d\d:\d\d)$/.test(p.checkedAt) && Date.parse(p.checkedAt)<=Date.now()+60000,'Use an observed ISO timestamp with zone.');
    if(p.stage==='public')need(p,'publicEvidence');
    if(p.mode!=='reel')need(p,'changeFrom deltaEvidence availability');
    for(const k of ['runtimeInspected','safeSampleOnly','rehearsedEndToEnd','rehearsalMatched','failureChecked','resetVerified','permissionsConfirmed'])check(p[k]===true,'Not confirmed: '+k);
  }
  check(Array.isArray(p.shots)&&p.shots.length>0,'No actions mapped.');
  let prev=0;
  for(const s of p.shots){
    need(s,p.mode==='story'?'before input outcome':'before input focus movement outcome recovery');
    check([s.start,s.action,s.readable,s.holdTo].every(sec)&&prev<=s.start&&s.start<=s.action&&s.action<=s.readable&&s.readable<s.holdTo,'Invalid shot order: '+s.input);
    if(s.holdTo-s.readable<1.5-1e-9)need(s,'shortHoldReason');
    prev=s.holdTo;
  }
  return key(p);
}
function checkSurface(p,actual){
  check(p.shots.at(-1).holdTo<=actual.durationSeconds,'Final hold exceeds the film.');
  if(studio(p))check(actual.width===1080&&actual.height===1920,'Reel review requires the full portrait export.');
}
export function assess(p,receipt,actual,r){
  check(receipt.plan===preflight(p),'Changed plan or build: renew the check and review.');
  for(const k of ['picture','clip','durationSeconds','width','height'])check(receipt[k]===actual[k],'Different review file or picture: '+k);
  check(r.clip===actual.clip,'Report is for another clip.');
  checkSurface(p,actual);
  need(r,'reviewer method firstRetelling comparison');
  check(id(r.reviewer)!==id(p.maker),'Maker cannot self-review.');
  check(r.method==='playback' || r.method==='frames','Identify playback or frames.');
  for(const k of ['freshContext','onlyMutedClip','firstResponseSaved'])
    check(r[k]===true,'Unverified first viewing: '+k);
  // Null is undecided. A known false inference already requires repair, even in samples.
  const comparisons=['actionMatches','outcomeMatches','rolesMatch','noInventedEffect'];
  if(p.story) comparisons.push('takeawayMatches','wrongReadingRuledOut');
  const wrong=comparisons.filter(k=>r[k]===false);
  if(wrong.length) throw Object.assign(Error('Viewer mismatch: '+wrong.join(', ')),{verdict:'REVISE'});
  need(r,'problemSeen actionSeen resultSeen uncertainty');
  need(r,p.mode==='story'?'rolesSeen':'humanVsApp');
  if(p.mode!=='story')check(r.buildRechecked===true,'Review incomplete: buildRechecked');
  check(sec(r.proofAt)&&r.proofAt<actual.durationSeconds,'Give a real proof time.');
  check(p.shots.some(s=>s.readable<=r.proofAt&&r.proofAt<=s.holdTo),'Reviewer time misses every mapped result. Inspect the discrepancy, do not coach.');
  for(const k of [...comparisons,'claimsChecked','privacyChecked'])check(r[k]===true,'Review incomplete: '+k);
  if(r.method==='frames'){
    need(r,'sampling');
    check(r.independentPlayback===true,'Frame evidence only. Need a fresh independent normal-speed viewing.');
    need(r,'playbackReviewer playbackRetelling');
    check(![id(p.maker),id(r.reviewer)].includes(id(r.playbackReviewer)),'Need a different unbriefed playback reviewer.');
  }
  check(r.mutedAtSpeed===true && r.destinationChecked===true,'Check the muted film at speed and at the destination size.');
  return 'REVIEW EVIDENCE COMPLETE · internal only; not release, publication or scheduling approval.';
}
// Producer-only records sit beside the receipt. Never put them in the viewing folder.
const answerPath=(receipt,second)=>join(dirname(receipt),second?'playback.json':'first.json');
function record(p,plan,[path,reviewer,option],reply,screen){
  const receipt=read(path), second=option==='--playback';
  check(!option||second,'Unknown record option.');
  check(receipt.plan===plan && valid(receipt.clip),'Stale receipt.');
  check(valid(reviewer)&&id(reviewer)!==id(p.maker),'Need a separate reviewer.');
  if(second) {
    check(!studio(p)||screen,'Studio playback requires view.');
    const first=read(answerPath(path,false));
    check(first.receipt===key(receipt)&&id(reviewer)!==id(first.reviewer),'Need a fresh playback reviewer.');
  }
  const verbatim=reply??readFileSync(0,'utf8');
  check(verbatim.trim(),'No first response.');
  const entry={receipt:key(receipt),reviewer,verbatim};
  if(screen)entry.viewing={route:'local-once',...screen};
  writeFileSync(answerPath(path,second),JSON.stringify(entry),{flag:'wx',mode:0o400});
  return {[second?'playbackId':'firstId']:key(entry)};
}
function verifyAnswer(path,receipt,report,second=false){
  const entry=read(answerPath(path,second));
  const [hash,alias,quote]=second ? ['playbackId','playbackReviewer','playbackRetelling'] :
    ['firstId','reviewer','firstRetelling'];
  check(entry.receipt===key(receipt)&&key(entry)===report[hash]&&entry.reviewer===report[alias],
    'Stale or changed first response: '+hash);
  if(receipt.studio){
    check(entry.verbatim.trim()===report[quote]?.trim(),'Preserve the entire first response.');
    if(entry.viewing && !second)check(report.method==='playback','Cannot relabel a playback as frames.');
    if(second || report.method==='playback'){
      const viewing=entry.viewing;
      check(viewing?.route==='local-once' && sec(viewing.elapsed) && viewing.elapsed+0.12>=receipt.durationSeconds
        && [viewing.width,viewing.height].every(n=>Number.isInteger(n)&&n>0),
        'Missing isolated playback. Use view with a new unbriefed reviewer.');
    }
  }
  check(valid(report[quote])&&entry.verbatim.includes(report[quote]),'Quote the original retelling verbatim.');
}
// Consume the existing export checker receipt. Never run a second export validator.
async function technicalStatus(master,path){
  if(!path)return 'missing';
  const receipt=read(path);
  need(receipt,'method artifact_sha256');
  check(['pass','fail'].includes(receipt.status),'Unknown technical status.');
  const hash=createHash('sha256');
  for await(const chunk of createReadStream(master))hash.update(chunk);
  return hash.digest('hex')===receipt.artifact_sha256 ? receipt.status : 'stale';
}
async function main([op,planPath,...args]){
  check(planPath&&['bind','preflight','packet','record','view','check'].includes(op),'See evidence-v1/protocol.md for usage.');
  const p=read(planPath);
  if(op==='bind')return bind(p,args[0]);
  if(studio(p))check(p.story,'Attach the story fields and bind the current private brief.');
  const plan=preflight(p);
  if(op!=='preflight')beforePacket(p,need);
  if(op==='preflight')return {plan,status:'Recorded evidence complete. Confirm current scope and approval before capture.'};
  if(op==='record')return record(p,plan,args);
  if(op==='view'){
    const [master,clip,path,reviewer,flag]=args;
    const receipt=read(path), second=flag==='--playback';
    check(!flag||second,'Unknown view option.');
    check(receipt.plan===plan&&valid(reviewer)&&id(reviewer)!==id(p.maker),'Check the plan and use a fresh reviewer.');
    check(!existsSync(answerPath(path,second)),'First response already recorded.');
    if(second) {
      const first=read(answerPath(path,false));
      check(first.receipt===key(receipt)&&id(first.reviewer)!==id(reviewer)&&!first.viewing,'Need a fresh reviewer after frames.');
    }
    const actual=checkCopy(master,clip);
    checkSurface(p,actual);
    for(const k of Object.keys(actual))check(receipt[k]===actual[k],'Changed clip or master: '+k);
    const bytes=readFileSync(clip);
    check(createHash('sha256').update(bytes).digest('hex')===receipt.clip,'Clip changed.');
    const viewer=openViewer(bytes,actual.durationSeconds,p.mode==='story',(reply,screen)=>
      record(p,plan,[path,reviewer,flag],reply,screen));
    console.error(await viewer.url);
    return viewer.done;
  }
  if(op==='packet'){
    const [master,folder,flag]=args;
    check(flag==='--privacy-checked','Inspect the entire picture and confirm safe sharing first.');
    const packet={plan,...makeCopy(master,folder)};
    checkSurface(p,packet);
    if(studio(p))packet.studio=true;
    return packet;
  }
  const [master,clip,path,file,flag,tech]=args;
  check(file&&(!flag||flag==='--technical'),'Expected PLAN MASTER CLIP RECEIPT REPORT [--technical FILE].');
  const technical=await technicalStatus(master,tech).catch(()=>'invalid');
  let comprehension;
  try {
    const receipt=read(path),report=read(file);
    if(studio(p))check(receipt.studio===true,'Missing Studio review packet.');
    verifyAnswer(path,receipt,report);
    comprehension=assess(p,receipt,checkCopy(master,clip),report);
    if(report.method==='frames'){
      verifyAnswer(path,receipt,report,true);
      if(receipt.studio) {
        if(report.playbackMatches===false)throw Object.assign(Error('Playback contradicts the intended meaning.'),{verdict:'REVISE'});
        check(report.playbackMatches===true,'Reconcile both independent readings.');
      }
    }
  } catch(e) {
    e.message+=' · technical '+technical;
    if(technical==='fail')e.verdict='REVISE';
    throw e;
  }
  if(technical==='fail')throw Object.assign(Error('Technical check failed. '+comprehension),{verdict:'REVISE'});
  check(technical==='pass','Technical receipt '+technical+'. '+comprehension);
  return {technical,comprehension,outcome:'ready_for_final_review'};
}
if(process.argv[1]&&realpathSync(process.argv[1])===fileURLToPath(import.meta.url)){
  try{ console.log(JSON.stringify(await main(process.argv.slice(2)),null,2)); }
  catch(e){ console.error((e.verdict||'HOLD')+': '+e.message);process.exitCode=e.verdict==='REVISE'?1:2; }
}
