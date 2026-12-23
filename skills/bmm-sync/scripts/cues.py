"""Place edited narration and an optional, local soundtrack on a common clock."""
import argparse, json, os, subprocess
from pathlib import Path
import numpy as np
import librosa

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument("dest",type=Path,help="New private cue JSON")
ap.add_argument("--voice",type=Path,help="Edited timeline.json from bmm-voice")
ap.add_argument("--lead",type=float,default=0,help="Start of edited speech in the Reel, seconds")
ap.add_argument("--music",type=Path,help="Local audio or video with a music track")
ap.add_argument("--duration",type=float,help="Seconds before the silent signature")
offset=ap.add_mutually_exclusive_group()
offset.add_argument("--start",type=float,help="Song time at the start of the Reel")
offset.add_argument("--anchor",type=float,nargs=2,metavar=("SONG_TIME","REEL_TIME"))
ap.add_argument("--fps",type=int,default=30)
a=ap.parse_args()
os.umask(0o077)
if not(a.music or a.voice) or a.lead<0 or a.fps<1:ap.error("Provide music or an edited voice timeline and a valid start time")
if a.dest.exists():ap.error("Choose a new filename")
source=json.loads(a.voice.read_text()) if a.voice else {}
end=a.duration or (source.get('duration',0)+a.lead)
if end<=0 or (a.voice and end < a.lead+source["duration"]-.0001):ap.error("Set the narration and music bed length before the signature")
def event(t):
    return {"seconds":round(float(t),4),"frame":round(t*a.fps)}
out={"fps":a.fps,"bed_end":event(end),"speech":[],"duck":[]}
for word in source.get("words",[]):
    t=a.lead+word["start"]
    z=a.lead+word["end"]
    out["speech"].append(dict(**event(t),text=word["text"],end=event(z),confidence=word.get("confidence")))
    duck=out["duck"]
    if duck and t-duck[-1][1]<.32:duck[-1][1]=round(min(end,z+.18),4)
    else:duck.append([round(max(0,t-.1),4),round(min(end,z+.18),4)])
if a.music:
    if a.anchor and not (0<=a.anchor[1]<=end):ap.error("Anchor outside edit")
    start=(a.anchor[0]-a.anchor[1]) if a.anchor else (a.start or 0)
    if start<0:ap.error("Anchor would require music before the start of the recording")
    rate=22050
    ff=Path(os.environ.get('MOTION',Path.home()/'Library/Application Support/Build Me Maybe/Production/motion'))/'bin/ffmpeg'
    if not ff.is_file():
        ff=Path(os.environ.get('BMM_LAB',Path.home()/'Library/Application Support/Build Me Maybe/Production'))/'bin/ffmpeg'
    pcm=subprocess.check_output([str(ff) if ff.exists() else "ffmpeg","-nostdin","-v","error","-i",str(a.music.resolve(strict=True)),"-ss",str(start),"-t",str(end),"-map","0:a:0","-ar",str(rate),"-ac","1","-f","f32le","-"])
    x=np.frombuffer(pcm,dtype="<f4")
    if len(x)<(end-.035)*rate:ap.error("Not enough music after the cue. Choose an earlier in-point.")
    if not len(x) or np.max(abs(x))<.00001:ap.error("Silent music")
    hop=256
    strength=librosa.onset.onset_strength(y=x,sr=rate,hop_length=hop)
    peaks=librosa.onset.onset_detect(onset_envelope=strength,sr=rate,hop_length=hop,units="time")
    bpm,beats=librosa.beat.beat_track(onset_envelope=strength,sr=rate,hop_length=hop,units="time",trim=False)
    def hit(t):
        return {**event(t),"source":round(start+float(t),4)}
    out["music"]={"in":round(start,5),"out":round(start+end,5),
        "estimated_bpm":round(float(np.ravel(bpm)[0]),2) if len(beats)>=4 else None,
        "beats":[hit(t) for t in beats if t<end],"attacks":[hit(t) for t in peaks if t<end]}
    if a.anchor:out['music']['anchor']=hit(a.anchor[1])
    print(len(beats),"estimated beats.",len(peaks),"onsets. Verify by ear.")
with a.dest.open("x") as f:json.dump(out,f,indent=2,ensure_ascii=False,allow_nan=False)
print(len(out["speech"]),"words,",len(out["duck"]),"suggested music ducking intervals.",a.dest)
