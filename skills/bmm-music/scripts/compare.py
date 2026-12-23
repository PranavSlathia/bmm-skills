"""Make private Cinetic comparisons and Instagram timing cards from exact recordings."""
import argparse, json, math, os, re, subprocess, sys, tempfile
from pathlib import Path
from fractions import Fraction
import numpy as np
import pyloudnorm as pyln
import soundfile as sf

LAB=Path(os.environ.get('BMM_LAB',Path.home()/'Library/Application Support/Build Me Maybe/Production'))
os.environ['PATH']=str(LAB/'bin')+os.pathsep+os.environ['PATH']
SK=Path(__file__).resolve().parents[2]
HZ=48000
def req(ok,msg):
    if not ok:raise SystemExit(msg)
def stamp(t):
    m=round(t*1000)
    return f'{m//60000:02}:{m//1000%60:02}.{m%1000:03}'
def read(file,start,seconds):
    req(start>=0,'Anchor falls before available recording')
    audio=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-protocol_whitelist','file,pipe',
          '-i',str(file),'-map','0:a:0','-ss',str(start),'-t',str(seconds),'-ar',str(HZ),'-ac','2','-f','f32le','-'])
    x=np.frombuffer(audio,dtype='<f4').reshape(-1,2).astype('float64')
    n=round(seconds*HZ)
    req(abs(n-len(x))<=50 and np.isfinite(x).all(),f'Check length and in-point of {file.name}')
    return np.pad(x[:n],((0,max(0,n-len(x))),(0,0)))
def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan',type=Path)
    ap.add_argument('out',type=Path)
    ap.add_argument('--speaker',action='store_true')
    a=ap.parse_args()
    plan=json.loads(a.plan.read_text())
    root=a.plan.resolve().parent
    def file(name):
        f=(root/Path(name).expanduser()).resolve(strict=True)
        req(f.is_file(),f'Not a file {f.name}')
        return f
    out=a.out.resolve()
    req(not out.exists(),'Choose a fresh folder')
    pic=file(plan['picture'])
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(pic)]))['streams']
    v=next(t for t in streams if t['codec_type']=='video')
    fps=Fraction(v['avg_frame_rate'])
    req(fps==30 and v['codec_name']=='h264','Use a studio 30 fps H.264 picture')
    duration=int(v['nb_frames'])/30
    end=plan.get('music_end',duration-1.8)
    req(.4<end<=duration and duration<=300,'Check bed duration')
    bed=round(end*HZ)
    base=read(file(plan['base']),0,duration)
    req(np.max(np.abs(base[bed:]),initial=0)<.001,'Check base stem for sound over silent ending')
    base[bed:]=0
    base_db=float(plan.get('base_db',0))
    req(-30<=base_db<=0,'Base trim must be between -30 and 0 dB')
    base*=10**(base_db/20)
    points=plan['points']
    req(all(0<=p['frame']<int(v['nb_frames']) and isinstance(p['frame'],int) for p in points),'Check cue frame')
    req(1<=len(plan['takes'])<=12,'Use 1–12 approved local recordings')
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        tmp=Path(td)
        files=[]
        cuefile=tmp/'points.json'
        cuefile.write_text(json.dumps(points,indent=2))
        cards=[]
        for i,t in enumerate(plan['takes']):
            key=chr(65+i)
            title=t['name']
            req(title.strip() and t.get('basis','').strip(),'Give each exact recording a title and source note')
            path=file(t['file'])
            dest=tmp/(key+'-'+(re.sub(r'[^\w. -]','',title).strip()[:75] or 'mix')+'.wav')
            if t.get('control'):
                mix=read(path,0,duration)
                req(np.max(abs(mix[bed:]),initial=0)<.001,'Control plays into silent signature')
                card=[key+' · '+title,t['basis'],'Complete reference mix. No Instagram overlay.']
            else:
                offset=0.
                if 'origin' in t: offset=float(t['origin'])
                elif path.name in ('guide.wav','guide.mp3') and path.with_name('source.json').is_file():
                    offset=float(json.loads(path.with_name('source.json').read_text())['origin'])
                anchor=float(t['anchor'])
                mark=int(t['frame'])/30
                start=anchor-mark
                req(0<=mark<end and start>=0 and t['frame']==int(t['frame']),'Bad anchor frame or source time')
                x=read(path,start-offset,end)
                loud=pyln.Meter(HZ).integrated_loudness(x)
                req(math.isfinite(loud),'Music is silent')
                gain=np.full(bed,10**((float(t.get('lufs',-18))-loud)/20))
                # Use the same envelope across the mixes. The private reference is untouched.
                clock=np.arange(bed)/HZ
                for l,r,db in plan.get('duck',[]):
                    req(0<=l<=r<=end and -48<=db<=0,'Invalid music attenuation range')
                    depth=np.minimum(np.clip((clock-l+.1)/.1,0,1),np.clip((r+.21-clock)/.21,0,1))
                    gain*=10**(db*depth/20)
                gain[:576]*=np.linspace(0,1,576)
                fade=min(bed,max(1,round(HZ*plan.get('fade',.32))))
                gain[-fade:]*=np.linspace(1,0,fade)
                mix=base.copy()
                mix[:bed]+=x*gain[:,None]
                card=[key+' · '+title,t['basis'],
                      'Source in '+stamp(start)+' → out '+stamp(start+end)+' at 1×',
                      'Picture '+stamp(mark)+f' (frame {t["frame"]}) ↔ source '+stamp(anchor)+' · '+t['event'],
                      'Check '+' · '.join(f"{stamp(p['frame']/30)} ↔ {stamp(start+p['frame']/30)} {p['action']}" for p in points if p['frame']/30<end),
                      'Fade by '+stamp(end)+' · full-length alternative ends at '+stamp(start+duration)+' and covers the signature.',
                      'Instagram edition and in-app controls unverified. Match by ear and check the end.']
            mix[bed:]=0
            sf.write(dest,mix*(.88/max(np.max(np.abs(mix)),.88)),HZ,subtype='PCM_24')
            files.append(str(dest))
            cards.append('\n'.join(card))
        room=tmp/'comparison'
        cmd=[sys.executable,'-B',str(SK/'cinetic-studio/scripts/listen.py'),*files,'--compare','--picture',str(pic),
             '--fps','30','--title',plan.get('title','Private comparison'),'--cues',str(cuefile),'--out',str(room)]
        if a.speaker:cmd.append('--speaker')
        subprocess.run(cmd,check=True)
        (room/'Instagram.txt').write_text('Private comparison · times belong to these recordings only\nPicture '+stamp(duration)+' · bed '+stamp(end)+f' · 30 fps · base {base_db:g} dB\n\n'+'\n\n'.join(cards)+'\n')
        (room/'points.json').write_bytes(cuefile.read_bytes())
        from room import personalise
        personalise(room,cards)
        room.rename(out)
        print(out/'index.html')
if __name__=='__main__':
    os.umask(0o077)
    run()
