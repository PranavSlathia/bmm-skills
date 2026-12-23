"""Frame-cued private comedy premixes. Local 48 kHz WAV inputs only."""
import argparse
import json
import math
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000

def need(test, message):
    if not test:
        raise ValueError(message)

def seconds(value):
    need(type(value) in (int,float) and math.isfinite(value) and value >= 0, 'Expected non-negative seconds')
    return round(value * SR)

def gain(value):
    need(type(value) in (int,float) and -120 <= value <= 36, 'Gain must be in [-120,36] dB')
    return 10**(value / 20)

def mix(plan, dest):
    spec = json.loads(plan.read_text())
    fps, frames = spec.get('fps',30), spec['frames']
    need(not dest.exists(), 'Choose a fresh output directory')
    need(type(fps) is int and 1 <= fps <= 240 and type(frames) is int and 0 < frames <= 300*fps, 'Expected a short integer-frame cut up to five minutes')
    n = round(SR*frames/fps)
    tracks = {b:np.zeros((n,2),dtype='float32') for b in ('music','voice','fx')}
    log, voices = [], []
    need(spec['events'], 'No events')
    for event in spec['events']:
        f, bus, source = event['frame'], event['bus'], event['source']
        need(type(f) is int and 0 <= f < frames and bus in tracks and isinstance(source,str) and source.strip(), 'Check frame, bus and source')
        path = (plan.parent / event['file']).resolve(strict=True)
        need(path.is_file() and path.suffix.lower()=='.wav','Supply a local WAV file')
        start = seconds(event.get('in',0))
        with sf.SoundFile(path) as snd:
            need(snd.format in ('WAV','WAVEX','RF64') and snd.samplerate==SR and snd.channels in (1,2),'Need mono or stereo 48 kHz WAV')
            size = seconds(event['length']) if 'length' in event else len(snd)-start
            need(0 < size <= 300*SR and start+size <= len(snd),'Check selected source duration')
            snd.seek(start)
            a = snd.read(size,dtype='float32',always_2d=True)
        need(len(a)==size and np.isfinite(a).all(),'Invalid sound data')
        align = event.get('align','start')
        if align=='peak':
            need(np.max(abs(a))>0,'Cannot align a silent peak')
            offset=int(np.argmax(abs(a).max(axis=1)))
        else:
            offset=0 if align=='start' else seconds(align)
        need(offset < size, 'Cue outside segment')
        at=round(f*SR/fps)
        pos=at-offset
        fade_in,fade_out=seconds(event.get('fade_in',0)),seconds(event.get('fade_out',0))
        need(fade_in+fade_out<=size,'Fades overlap')
        if fade_in:a[:fade_in]*=np.linspace(0,1,fade_in)[:,None]
        if fade_out:a[-fade_out:]*=np.linspace(1,0,fade_out)[:,None]
        a*=gain(event.get('gain_db',0))
        left,right=max(0,pos),min(n,pos+size)
        tracks[bus][left:right]+=a[left-pos:right-pos]
        if bus=='voice':voices.append((left,right))
        log.append(dict(event,hit_sample=at,source_hit_sample=start+offset,first_sample=left,
                        end_sample=right,head_trim=left-pos,tail_trim=pos+size-right))
    env=np.ones(n,'float32')
    for t,u,db in spec.get('duck',[]):
        l,r=seconds(t),seconds(u)
        need(l<r<=n and db<=0,'Check duck interval and depth')
        z=gain(db)
        a,b=max(0,l-1920),min(n,r+5760)
        shape=np.interp(np.arange(a,b),[l-1920,l,r,r+5760],[1,z,z,1])
        env[a:b]=np.minimum(env[a:b],shape)
    tracks['music']*=env[:,None]
    tracks['clean']=tracks['voice']+tracks['fx']
    tracks['mix']=tracks['clean']+tracks['music']
    peak=max(float(np.max(abs(y))) for y in tracks.values())
    need(peak>0 and math.isfinite(peak),'Check empty or overloaded mix')
    scale=min(1.,.86/peak)
    gaps=[];prev=0
    for l,r in sorted(voices):
        if prev and l>prev:gaps.append((prev/SR,l/SR))
        prev=max(prev,r)
    receipt=dict(fps=fps,frames=frames,samples=n,gain=scale,events=log,
                 longest_inner_voice_gap=max(gaps,key=lambda x:x[1]-x[0],default=None),duck=spec.get('duck',[]))
    dest.mkdir(parents=True,exist_ok=False,mode=0o700)
    for key,y in tracks.items():
        sf.write(dest/(key+'.wav'),y*scale,SR,subtype='PCM_24')
    (dest/'receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False))
    return receipt

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('plan',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    r=mix(args.plan,args.output)
    print(r['frames'],'frames,',len(r['events']),'events. Check trims and speech gaps in',args.output/'receipt.json')
