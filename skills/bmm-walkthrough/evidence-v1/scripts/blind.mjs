// One unlabelled H.264 review copy. Node 18+, FFmpeg + ffprobe. No account/network calls.
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {mkdirSync,readFileSync,realpathSync,readdirSync,lstatSync,statSync,unlinkSync,rmdirSync,chmodSync} from 'node:fs';
import {resolve,join,extname,basename,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
const requireOK=(ok,reason)=>{ if(!ok) throw Error(reason); };
function run(bin,args) {
  const result=spawnSync(bin,['-v','error',...args],{encoding:'utf8',timeout:240000,maxBuffer:24*1024*1024});
  requireOK(!result.error && !result.status && !result.stderr.trim(), `${bin}: ${result.error?.message||result.stderr.trim().slice(0,250)||'failed'}`);
  return result.stdout;
}
const probe=p=>JSON.parse(run('ffprobe',['-protocol_whitelist','file','-show_streams','-show_format','-show_chapters','-of','json',p]));
const digest=buf=>createHash('sha256').update(buf).digest('hex');
// Hash decoded frame content and presentation timestamps. Ignore only container headers.
function frames(p){
  const rows=run('ffmpeg',['-nostdin','-protocol_whitelist','file','-i',p,'-map','0:v:0','-an','-fps_mode','passthrough','-f','framehash','-hash','sha256','-']);
  const lines=rows.split('\n').filter(l=>l && (!l.startsWith('#')||l.startsWith('#tb ')));
  requireOK(lines.length>2,'No moving-image stream.'); return digest(lines.join('\n'));
}
export function checkCopy(input,output){
  const folder=dirname(output);
  requireOK(basename(output)==='clip.mp4' && lstatSync(output).isFile() &&
    lstatSync(folder).isDirectory() && readdirSync(folder).length===1,'Isolate clip.mp4 in its own private folder.');
  const a=probe(input),b=probe(output),v=a.streams.find(s=>s.codec_type==='video'),w=b.streams[0];
  requireOK(v?.codec_name==='h264' && w?.codec_type==='video' && w.codec_name==='h264' && b.streams.length===1 && !b.chapters?.length,'Expect one H.264 picture stream, no sound, subtitles, data or chapters.');
  requireOK(!w.disposition?.attached_pic && !w.closed_captions && !w.side_data_list?.some(s=>s.rotation),'Use an upright H.264 review master without attached art or captions tracks.');
  requireOK(!Object.keys(b.format.tags||{}).some(k=>!['major_brand','minor_version','compatible_brands','encoder'].includes(k)) && !Object.keys(w.tags||{}).some(k=>!['language','handler_name','vendor_id','encoder'].includes(k)),'Unexpected metadata, inspect before handoff.');
  requireOK((w.tags?.handler_name||'VideoHandler')==='VideoHandler','Unexpected track label.');
  requireOK(v.width===w.width && v.height===w.height && v.sample_aspect_ratio===w.sample_aspect_ratio &&
    v.duration===w.duration,'Different display geometry or duration.');
  const f=frames(input); requireOK(f===frames(output),'Different picture or timing. Do not use this copy.');
  return {picture:f,clip:digest(readFileSync(output)),durationSeconds:Number(w.duration||b.format.duration),width:w.width,height:w.height};
}
export function makeCopy(src,dir){
  requireOK(src&&dir,'Usage: node blind.mjs MASTER.mp4 NEW-PRIVATE-FOLDER');
  const input=realpathSync(src),folder=resolve(dir),out=join(folder,'clip.mp4');
  requireOK(statSync(input).isFile() && ['.mp4','.mov','.m4v'].includes(extname(input).toLowerCase()),'Use a local H.264 MP4 or MOV.');
  const v=probe(input).streams.find(s=>s.codec_type==='video');
  requireOK(v?.codec_name==='h264'&&!v.disposition?.attached_pic&&!v.side_data_list?.some(s=>s.rotation),'Supply an upright H.264 review master.');
  mkdirSync(folder,{mode:0o700});
  try {
    run('ffmpeg',['-nostdin','-n','-protocol_whitelist','file','-i',input,'-map','0:v:0','-c:v','copy','-bsf:v','filter_units=remove_types=6','-an','-sn','-dn','-map_chapters','-1','-map_metadata','-1','-map_metadata:s:v','-1','-metadata:s:v:0','handler_name=VideoHandler','-movflags','+faststart',out]);
    chmodSync(out,0o600);return checkCopy(input,out);
  } catch(e){try{unlinkSync(out)}catch{} try{rmdirSync(folder)}catch{} throw e;}
}
if(process.argv[1] && realpathSync(process.argv[1])===fileURLToPath(import.meta.url)){
  try { console.log(JSON.stringify(makeCopy(...process.argv.slice(2)),null,2)); }
  catch(e){ console.error('HOLD: '+e.message);process.exitCode=2; }
}
