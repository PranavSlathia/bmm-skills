"""Local speech edit and timing map for short, isolated studio takes."""
import argparse, hashlib, json, math, os, re, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal
import pyloudnorm as pyln

R=48000
FPS=30
LAB=Path(os.environ.get("BMM_LAB",Path.home()/"Library/Application Support/Build Me Maybe/Production"))
MOTION=Path(os.environ.get("MOTION",Path.home()/"Library/Application Support/Build Me Maybe/Production/motion"))
os.environ["PATH"]=os.pathsep.join([str(MOTION/"bin"),str(LAB/"bin"),os.environ.get("PATH","")])
os.environ.setdefault("NUMBA_NUM_THREADS","2")
FILLER=re.compile(r"(?:u+m+|u+h+|u+h+m+|e+r+m+|a+h+|e+r+|h+m+)",re.I)

def check(condition,msg):
    if not condition: raise ValueError(msg)

def proc(*args):
    return subprocess.check_output([str(x) for x in args])

def dump(p,value):
    p.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n")

def stamp(t):
    ms=round(1000*t)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"

def speech(x,model):
    import torch,whisper
    torch.set_num_threads(min(os.cpu_count() or 2,4))
    path=LAB/"models"/(model+".pt")
    check(path.is_file(),f"Missing local model {model}. No download attempted.")
    with path.open('rb') as f: digest=hashlib.file_digest(f,"sha256").hexdigest()
    check(digest==whisper._MODELS[model].split('/')[-2],"Local Whisper checksum mismatch")
    m=whisper.load_model(str(path),device='cpu')
    y=signal.resample_poly(x,1,3).astype(np.float32)
    result=m.transcribe(y,language='en' if model.endswith(".en") else None,fp16=False,
        word_timestamps=True,temperature=0.0,condition_on_previous_text=False,verbose=None,
        initial_prompt="Um, uh, ah, I mean, hmm." if model.endswith(".en") else None)
    return [dict(text=w['word'].strip(),start=float(w['start']),end=float(w['end']),
                 confidence=round(float(w['probability']),3)) for s in result['segments'] for w in s['words']]

def runs(mask):
    return np.flatnonzero(np.diff(np.r_[False,mask,False].astype('i1'))).reshape(-1,2)

def gaps(x):
    # Retain actual quiet edges. VAD protects low-energy words from being erased as gaps.
    import webrtcvad
    n=len(x)//480
    db=10*np.log10(1e-11+np.mean(x[:n*480].reshape(n,480)**2,axis=1))
    floor=float(np.clip(min(np.percentile(db,12)+8,np.percentile(db,88)-23),-55,-38))
    speech=webrtcvad.Vad(2)
    pcm=(np.clip(x[:n*480],-1,.9999)*32768).astype('<i2').reshape(n,480)
    voice=np.array([speech.is_speech(row.tobytes(),R) for row in pcm])
    quiet=db<floor
    return [(a/100,b/100) for a,b in runs(quiet) if b-a>=12 and voice[a+10:b].mean()<.45]

def plan(x,words,pause):
    silence=gaps(x)
    total=len(x)/R
    edits=[]
    flags=[]
    used=set()
    for i,w in enumerate(words):
        w["id"]=i+1
        w["filler"]=bool(FILLER.fullmatch(w["text"].strip('.,!?;:—-… ').lower()))
        if w['confidence']<.55: flags.append(dict(word=i+1,reason='check recognition'))
    for j,((a,b),(c,d)) in enumerate(zip(silence,silence[1:])):
        if not .07<=c-b<=.80:continue
        near=[w for w in words if b-.13<=(w['start']+w['end'])/2<=c+.11]
        # A missing sound can be a short word, breath or hesitation. Never silently drop it.
        if not near:
            flags.append(dict(start=b,end=c,reason="unlabelled sound, listen"))
        if len(near)!=1 or not near[0]["filler"]:continue
        w=near[0]
        if w['confidence']<.48 or min(b-a,d-c)<.16 or j in used:continue
        if any(v is not w and v["start"]<c-.04 and v["end"]>b+.04 for v in words):continue
        edits.append(dict(kind="filler",start=a+min(.145,(b-a)*.58),end=d-min(.18,(d-c)*.62),word=w["id"],enabled=False))
        used.update([j,j+1])
    for j,(a,b) in enumerate(silence):
        if j in used or b-a<max(.68,pause+.24):continue
        edge=(a<.03 or total-b<.03)
        start=a+(.05 if a<.03 else pause*.47)
        end=b-(.08 if total-b<.03 else pause*.53)
        if any(start+.06<(w["start"]+w["end"])/2<end-.06 for w in words):
            flags.append(dict(start=a,end=b,reason="word overlaps pause, listen"))
        else:
            edits.append(dict(kind="edge" if edge else "pause",start=start,end=end,enabled=True))
    for w in words:
        if w['filler'] and not any(e.get('word')==w["id"] for e in edits):
            flags.append(dict(word=w["id"],reason="possible hesitation, listen"))
    for i,e in enumerate(sorted(edits,key=lambda s:s['start'])):
        e.update(id=i+1,start=math.ceil(e["start"]*FPS)/FPS,end=math.floor(e["end"]*FPS)/FPS)
    return sorted(edits,key=lambda s:s['id']), flags, silence

def analyse(args):
    f=args.input.expanduser().resolve(strict=True)
    meta=json.loads(proc('ffprobe','-v','error','-show_streams','-of','json',f))['streams']
    audio=next((s for s in meta if s['codec_type']=='audio'),None)
    video=next((s for s in meta if s['codec_type']=='video' and not s.get('disposition',{}).get('attached_pic')),None)
    check(audio,"No audio stream")
    check(float(audio.get('duration',0))<1800,'Split long interviews into shorter takes')
    x=np.frombuffer(proc("ffmpeg","-nostdin","-v","error","-i",f,"-map","0:a:0","-ar",R,"-ac",1,"-f","f32le","-"),dtype="<f4")
    check(len(x)>R*.5 and np.isfinite(x).all() and abs(x).max()>.001,'No usable speech signal')
    words=speech(x,args.model)
    check(len(words)>0,"No speech recognised. Check language and input.")
    edits,flags,quiet=plan(x,words,args.pause)
    out=args.dest
    out.mkdir(parents=True,exist_ok=False)
    sf.write(out/"original.wav",x,R,subtype="FLOAT")
    stat=f.stat()
    dump(out/'plan.json',dict(source=str(f),source_bytes=stat.st_size,source_mtime=stat.st_mtime_ns,
         model=args.model,duration=len(x)/R,video_index=video['index'] if video else None,
         video_delay=round(float(video.get("start_time",0))-float(audio.get("start_time",0)),5) if video else 0,
         edits=edits,review=flags,words=words,quiet=quiet))
    (out/'transcript.txt').write_text(' '.join(w['text'] for w in words)+'\n')
    print(len(words),'estimated words,',len(edits),'candidate cuts,',len(flags),'items to review.',out/'plan.json')

def polished(x):
    # Gentle high-pass, modest compression and bounded gain. Preserve pitch and rate.
    filtered=signal.sosfilt(signal.butter(2,65,'highpass',fs=R,output='sos'),x)
    # Smooth a 30 ms RMS envelope to avoid chopping syllables.
    from scipy.ndimage import uniform_filter1d
    env=10*np.log10(1.e-10+np.maximum(0,uniform_filter1d(filtered**2,int(.030*R))))
    threshold=max(-32,float(np.percentile(env,90))-5)
    db=uniform_filter1d(np.minimum(0,(threshold-env)*.36),int(.075*R))
    y=filtered*10**(db/20)
    level=pyln.Meter(R).integrated_loudness(y)
    check(np.isfinite(level),"No measurable loudness")
    gain=min(10**(min(12,-18-level)/20),.845/max(abs(y).max(),1e-9))
    return y*gain

def subtitles(words,total):
    output=[]
    batch=[]
    for i,w in enumerate(words):
        batch.append(w)
        n=words[i+1] if i+1<len(words) else None
        if not n or len(batch)>=6 or w["end"]-batch[0]["start"]>=2.3 or n['start']-w['end']>.50 or w['text'].endswith(('.','?','!')):
            a=batch[0]['start']
            b=min(total,n['start'] if n else total,max(a+.48,w['end']+.08))
            if b<=a: b=min(total,a+.04)
            if b>a:
                output.append(f"{len(output)+1}\n{stamp(a)} --> {stamp(b)}\n"+' '.join(v["text"] for v in batch)+'\n')
            batch=[]
    return "\n".join(output)

def render(args):
    p=json.loads(args.plan.read_text())
    x,sr=sf.read(args.plan.parent/'original.wav')
    check(sr==R and x.ndim==1 and abs(len(x)/R-p['duration'])<.001,'Source WAV changed')
    cuts=[]
    for e in p['edits']:
        if not e['enabled'] and not (args.fillers and e['kind']=='filler'):continue
        a,b=[round(e[k]*FPS)/FPS for k in ['start','end']]
        check(0<=a<b<=len(x)/R,'Cut outside source')
        cuts.append((a,b))
    cuts.sort()
    keep=[]
    cursor=0
    for a,b in cuts:
        check(a>=cursor,'Overlapping cuts')
        if a>cursor:keep.append((cursor,a))
        cursor=b
    if cursor<len(x)/R:keep.append((cursor,len(x)/R))
    check(sum(b-a for a,b in keep)>.5,'Edit too short')
    segments=[]
    pieces=[]
    pos=0
    for a,b in keep:
        part=x[round(a*R):round(b*R)].copy()
        edge=min(len(part)//2,round(.006*R))
        if edge:
            ramp=np.sin(np.linspace(0,np.pi/2,edge))**2
            if a:part[:edge]*=ramp
            if b<len(x)/R:part[-edge:]*=ramp[::-1]
        pieces.append(part)
        segments.append(dict(source_in=a,source_out=b,edit_in=pos/R,edit_out=(pos+len(part))/R))
        pos+=len(part)
    edited=np.concatenate(pieces)
    out=args.dest
    out.mkdir(parents=True,exist_ok=False)
    sf.write(out/'timing-only.wav',edited,R,subtype='PCM_24')
    y=polished(edited)
    sf.write(out/'voice.wav',y,R,subtype='PCM_24')
    words=[]
    def convert(t):
        return t-sum(max(0,min(t,b)-a) for a,b in cuts)
    for w in p['words']:
        a,b=w['start'],w['end']
        if any(start<=(a+b)/2<end for start,end in cuts):continue
        a,b=[round(max(0,min(len(y)/R,convert(t))),4) for t in (a,b)]
        if b>a: words.append({**w,"start":a,"end":b,"frame":round(a*FPS)})
    dump(out/'timeline.json',dict(fps=FPS,duration=len(y)/R,cuts=cuts,segments=segments,words=words))
    (out/'voice.srt').write_text(subtitles(words,len(y)/R))
    if args.video:
        source=Path(p['source'])
        check(p["video_index"] is not None,"No source picture")
        check(abs(p['video_delay'])<1/FPS,'Source A/V offset needs manual alignment')
        check((source.stat().st_size,source.stat().st_mtime_ns)==(p['source_bytes'],p['source_mtime']),'Source changed')
        expr='+'.join(f'between(n,{round(a*FPS)},{round(b*FPS)-1})' for a,b in cuts)
        vf="fps=30,"+("select='not("+expr+")'," if expr else "")+"setpts=N/(30*TB),scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p"
        proc('ffmpeg','-nostdin','-v','error','-i',source,'-i',out/'voice.wav','-map',f"0:{p['video_index']}",'-map','1:a:0','-map_metadata','-1','-map_chapters','-1','-vf',vf,'-c:v','libx264','-crf','17','-preset','fast','-c:a','aac','-b:a','192k','-movflags','+faststart',out/'voice-picture.mp4')
        durations=[float(s['duration']) for s in json.loads(proc('ffprobe','-v','error','-show_streams','-of','json',out/'voice-picture.mp4'))['streams']]
        check(all(abs(len(y)/R-d)<=1/FPS+.001 for d in durations),"Source picture and sound durations need manual alignment")
    print(f"{len(x)/R:.3f} to {len(y)/R:.3f} seconds, {len(cuts)} cuts. Audition each join and check word timing.")

if __name__=='__main__':
    os.umask(0o077)
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest='action',required=True)
    a=sub.add_parser('analyse')
    a.add_argument('input',type=Path)
    a.add_argument('dest',type=Path)
    a.add_argument('--model',default='base.en',choices=['base.en','base','small.en','small'])
    a.add_argument('--pause',type=float,default=.39,help="Natural gap to retain in seconds")
    b=sub.add_parser('render')
    b.add_argument('plan',type=Path)
    b.add_argument('dest',type=Path)
    b.add_argument('--fillers',action='store_true',help="Use all isolated filler candidates for a review copy")
    b.add_argument('--video',action='store_true',help="Apply the same cuts to a camera recording at 30 fps")
    args=ap.parse_args()
    try:
        if args.action=='analyse':
            check(.18<=args.pause<=2,'Keep between .18 and 2 seconds')
            analyse(args)
        else: render(args)
    except (ValueError,OSError,subprocess.CalledProcessError) as exc:sys.exit(str(exc))
