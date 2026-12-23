"""Obtain a private, bounded MP3 audition plus a 48 kHz WAV for timing."""
import argparse, json, math, os, re, shutil, subprocess, tempfile
from pathlib import Path
from urllib.parse import urlsplit,parse_qs

LAB=Path(os.environ.get('BMM_LAB',Path.home()/'Library/Application Support/Build Me Maybe/Production'))
os.environ['PATH']=str(LAB/'bin')+os.pathsep+os.environ['PATH']
def youtube(s):
    u=urlsplit(s)
    if u.scheme!='https' or u.username or u.password or u.port:return
    id=None
    if u.hostname in ('www.youtube.com','youtube.com','music.youtube.com','m.youtube.com'):
        if u.path=='/watch': id=parse_qs(u.query).get('v',[''])[0]
        elif re.fullmatch('/(shorts|live)/[^/]+',u.path):id=u.path.split('/')[-1]
    elif u.hostname=='youtu.be':id=u.path.strip('/')
    if id and re.fullmatch('[A-Za-z0-9_-]{11}',id):return 'https://www.youtube.com/watch?v='+id

def get_section(url,a,b,folder):
    ydl=LAB/'.venv/bin/yt-dlp'
    cmd=[str(ydl) if ydl.exists() else 'yt-dlp','--ignore-config','--no-cache-dir',
         '--no-playlist','--socket-timeout','50','--retries','1','--extractor-retries','0',
         '--no-progress','--no-overwrites','--restrict-filenames','--no-part',
         '--download-sections',f'*{a:.6f}-{b:.6f}','-f','bestaudio/best',
         '--ffmpeg-location',str(LAB/'bin') if (LAB/'bin/ffmpeg').exists() else str(Path(shutil.which('ffmpeg')).parent),
         '--output',str(folder/'excerpt.%(ext)s'),'--print','after_move:filepath']
    if shutil.which('node'):cmd+=['--js-runtimes','node']
    r=subprocess.run(cmd+['--',url],capture_output=True,text=True,timeout=160)
    if r.returncode or not r.stdout.strip():raise SystemExit('Section unavailable. Check permission and source, or supply the file. No account fallback.')
    path=Path(r.stdout.strip().splitlines()[-1]).resolve(strict=True)
    if path.parent!=folder.resolve():raise SystemExit('Unexpected section path')
    return path

def main():
    os.umask(0o077)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',help='Local recording or official HTTPS YouTube video URL')
    cli.add_argument('start',type=float)
    cli.add_argument('end',type=float)
    cli.add_argument('out',type=Path)
    cli.add_argument('--basis',required=True,help='Private note on source, permission and intended usage')
    a=cli.parse_args()
    if not a.basis.strip() or not 0<=a.start<a.end or not math.isfinite(a.end) or a.end-a.start>300:cli.error('Check source permission and range (up to five minutes).')
    dest=a.out.resolve()
    if dest.exists():cli.error('Use a fresh folder')
    url=youtube(a.source)
    if '://' in a.source and not url:cli.error('Expected a local path or one YouTube video.')
    dest.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as td:
        tmp=Path(td)
        offset=max(0,a.start-1.5) if url else 0
        f=get_section(url,offset,a.end+.35,tmp) if url else Path(a.source).expanduser().resolve(strict=True)
        out=tmp/'take'
        out.mkdir()
        wav=out/'guide.wav'
        dur=a.end-a.start
        ff=['ffmpeg','-v','error','-nostdin','-protocol_whitelist','file,pipe','-i']
        subprocess.run(ff+[str(f),'-map','0:a:0','-ss',str(a.start-offset),'-t',str(dur),'-map_metadata','-1',
                        '-ar','48000','-ac','2','-c:a','pcm_s24le',str(wav)],check=True)
        length=float(subprocess.check_output(['ffprobe','-v','error','-of','csv=p=0','-show_entries','format=duration',str(wav)]))
        if abs(length-dur)>.01:cli.error('Source ended before the requested out-point')
        subprocess.run(ff+[str(wav),'-map_metadata','-1','-c:a','libmp3lame','-b:a','224k',str(out/'guide.mp3')],check=True)
        note=dict(source=url or f.name,origin=a.start,end=a.end,seconds=length,basis=a.basis,
                  check='Confirm the audible anchor on the source and Instagram. Remote section offsets can differ by codec padding.')
        (out/'source.json').write_text(json.dumps(note,indent=2)+'\n')
        out.rename(dest)
        print(f'{length:.3f}s private excerpt. Check the first transient and source offset.')
if __name__=='__main__':main()
