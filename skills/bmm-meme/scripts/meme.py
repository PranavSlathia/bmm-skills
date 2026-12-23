"""Public metadata and offline reference review. See references/sources.md."""
from __future__ import annotations
import argparse, csv, json, os, re, shutil, subprocess, sys, unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from html import escape
from itertools import combinations
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, urlencode, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "references/formats.json").read_text(encoding="utf-8"))
YT = Path.home() / "Library/Application Support/Build Me Maybe/Production/.venv/bin/yt-dlp"
TOP = "https://imgflip.com/memetemplates?sort=top-new"

def canonical(url):
    """Keep cue links for playback, but group by the underlying public post."""
    u = urlsplit(url.strip())
    if u.scheme != "https" or not u.hostname or u.username or u.password or re.search(r"[\s\\]",url):
        raise ValueError("Use a clean public HTTPS reference")
    host = u.hostname.removeprefix("www.").removeprefix("m.")
    if not re.fullmatch(r"[a-z0-9.-]+",host):
        raise ValueError("Invalid public host")
    path = u.path.rstrip("/")
    args = parse_qs(u.query)
    if host in ("youtu.be", "youtube.com"):
        match = re.fullmatch(r"/(?:(?:shorts|live|embed)/)?([\w-]{11})", path)
        key = match[1] if match else args.get("v",[""])[0]
        if re.fullmatch(r"[A-Za-z0-9_-]{11}",key):
            return "https://www.youtube.com/watch?v=" + key
    if host in ("x.com","twitter.com"):
        match = re.search(r"/status/([0-9]+)", path)
        if match:
            return "https://x.com/i/status/" + match[1]
    if host == "instagram.com":
        match = re.search(r"/(?:p|reels?)/([\w-]+)", path)
        if not match:
            raise ValueError("Exclude personal profile and collection links")
        return "https://www.instagram.com/p/" + match[1] + "/"
    keep = {k:v for k,v in args.items() if k in ("id","v","p","story_fbid")}
    return urlunsplit(("https",host,path,urlencode(keep,doseq=True),""))

def safe_link(url):
    key = canonical(url)
    if key.startswith("https://www.youtube.com/watch?v="):
        cue = parse_qs(urlsplit(url).query).get("t",[""])[0]
        return key + ("&t="+cue if re.fullmatch(r"[\dsmh]+",cue) else "")
    return key

def features(text):
    s = re.sub(r"[\W_]+"," ",unicodedata.normalize("NFKC",text).casefold()).strip()
    words = {w for w in s.split() if len(w)>1} - set("a an and are at by do for from how in is it of on the this to with".split())
    return {s[i:i+3] for i in range(len(s)-2)}, words

def similar(a,b):
    def jaccard(x,y):
        return len(x & y)/len(x | y) if x and y else 0.
    return max(jaccard(a[0],b[0]),jaccard(a[1],b[1]) if min(len(a[1]),len(b[1]))>=4 else 0.)

def command(cmd):
    p = subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,timeout=35,text=True,check=True)
    return p.stdout

def youtube(query,limit):
    exe = str(YT) if YT.is_file() else shutil.which("yt-dlp")
    if not exe:
        raise ValueError("yt-dlp unavailable")
    output = command([exe,"--ignore-config","--no-plugin-dirs","--no-cache-dir","--no-cookies",
        "--no-cookies-from-browser","--skip-download","--retries","0","--socket-timeout","10",
        "--flat-playlist","--extractor-args","youtubetab:approximate_date","--dump-json","--",
        f"ytsearch{limit}:{query}"])
    rows=[]
    for line in output.splitlines():
        v=json.loads(line)
        if not re.fullmatch(r"[\w-]{11}", v.get("id","")) or not v.get("title"):
            continue
        approx = v.get("upload_date") or ""
        rows.append(dict(Source="YouTube",URL="https://www.youtube.com/watch?v="+v["id"],
            Title=v["title"],Date=datetime.strptime(approx,"%Y%m%d").date().isoformat() if approx else "",
            Checked="Search result only",Approximate=True,Topic=query,Channel=v.get("channel") or ""))
    return rows

def new_templates():
    # Use the OS trust store. Do not pair separate lists of thumbnails and titles.
    body = command(["/usr/bin/curl","-q","--proto","=https","--silent","--fail",
                    "--max-time","18","--max-filesize","2000000",TOP])
    found={}
    for i,slug in re.findall(r'/meme/(\d+)/([a-zA-Z0-9_-]+)',body):
        found.setdefault(i,dict(name=slug.replace("-"," "),url=f"https://imgflip.com/meme/{i}/{slug}"))
    if not found:
        raise ValueError("No template links returned. Check the current page format.")
    return list(found.values())

def read_index(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        fields=set(reader.fieldnames or [])
        if "URL" not in fields or not fields.intersection({"Title","Video or post"}):
            raise ValueError("Expected CSV columns URL and Title or Video or post")
        return list(reader)

def group(rows,today,days):
    start=today-timedelta(days=days-1)
    grouped={}
    stats=Counter()
    for row in rows:
        stats["rows"]+=1
        url=(row.get("URL") or "").strip()
        try:
            key=canonical(url)
            title=(row.get("Title") or row.get("Video or post") or "").strip()
            if not title: raise ValueError("missing title")
            raw=(row.get("Date") or "").strip()
            when=date.fromisoformat(raw) if raw else None
        except ValueError:
            stats["invalid"]+=1
            continue
        if when and not start<=when<=today:
            stats["outside"]+=1
            continue
        group=grouped.setdefault(key,dict(source=row.get("Source") or urlsplit(key).hostname,
            title=title,date="",estimated=False,links=[],topics=[],checks=[],moments=[],channel=row.get("Channel") or ""))
        if when and (not group["date"] or group["estimated"] and not row.get("Approximate")):
            group["date"]=when.isoformat()
            group["estimated"]=bool(row.get("Approximate"))
        for field,value in [("links",safe_link(url)),("topics",row.get("Topic")),
                            ("checks",row.get("Checked")),("moments",row.get("Moment"))]:
            if value and value.strip() and value.strip() not in group[field]:
                group[field].append(value.strip())
    items=sorted(grouped.values(),key=lambda i:i["date"],reverse=True)
    stats["unique"]=len(items)
    stats["undated"]=sum(not i["date"] for i in items)
    stats["estimated"]=sum(i["estimated"] for i in items)
    stats["merged"]=stats["rows"]-stats["outside"]-stats["invalid"]-len(items)
    moments=defaultdict(list)
    for n,row in enumerate(items):
        for m in row["moments"]: moments[m].append(n)
    possible=[]
    # Review only. Same title or quote does not prove the videos are identical.
    titles=[features(i["title"]) for i in items]
    if len(items)<=1000:
        for a,b in combinations(range(len(items)),2):
            if len(items[a]["title"])>=14 and similar(titles[a],titles[b])>=.76:
                possible.append([a,b])
    else:
        stats["title_limit"]=1
    return dict(start=start.isoformat(),end=today.isoformat(),counts=dict(stats),items=items,
                sources=dict(Counter(i["source"] for i in items)),moments=dict(moments),possible=possible)

def formats(q):
    tokens=q.casefold().split()
    return [r for r in CATALOG if all(t in ' '.join(map(str,r.values())).casefold() for t in tokens)]

def run():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="task",required=True)
    f=sub.add_parser("formats",help="Offline structure lookup")
    f.add_argument("text",nargs="?",default="")
    p=sub.add_parser("review",help="Local CSV by default. Public requests only with --youtube or --imgflip")
    p.add_argument("--index",type=Path,action="append",default=[])
    p.add_argument("--youtube",action="append",default=[],metavar="PUBLIC_QUERY")
    p.add_argument("--limit",type=int,choices=range(1,51),default=12,metavar="1..50")
    p.add_argument("--imgflip",action="store_true")
    p.add_argument("--days",type=int,default=30)
    p.add_argument("--as-of",type=date.fromisoformat,default=datetime.now(timezone.utc).date())
    p.add_argument("--out",type=Path,required=True,help="A new private directory")
    args=parser.parse_args()
    if args.task=="formats":
        results=formats(args.text)
        print(f"{len(results)} matches")
        for r in results:
            print(f"{r['pattern']} · {r['name']} ({r['lines']}) — {r['best']}")
        return
    if not 1<=args.days<=3660 or not (args.index or args.youtube or args.imgflip):
        parser.error("Supply --index, --youtube or --imgflip, and a positive day count up to 3660.")
    if args.out.exists():
        parser.error("Select a fresh output directory.")
    if (args.youtube or args.imgflip) and args.as_of!=datetime.now(timezone.utc).date():
        parser.error("For historical reviews use a saved index only.")
    sources=[]
    rows=[]
    templates=[]
    for i,path in enumerate(args.index,1):
        batch=read_index(path)
        rows.extend(batch)
        sources.append(f"Local index {i} · {len(batch)} rows")
    unavailable=[]
    for query in args.youtube:
        try:
            fresh=youtube(query,args.limit)
            if not fresh: raise ValueError("No usable results")
            sources.append(f"YouTube · {query} · {len(fresh)} results before filtering")
            rows.extend(fresh)
        except (subprocess.SubprocessError,OSError,ValueError) as e:
            unavailable.append(f"YouTube · {query} · {type(e).__name__}")
    if args.imgflip:
        try:
            templates=new_templates()
            sources.append(f"Imgflip Top New · {len(templates)} links")
        except (subprocess.SubprocessError,OSError,ValueError) as e:
            unavailable.append(f"Imgflip · {type(e).__name__}")
    report=group(rows,args.as_of,args.days)
    report.update(coverage=sources,unavailable=unavailable,templates=templates,created=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    board=render(report)
    os.umask(0o077)
    args.out.mkdir(mode=0o700,parents=True)
    (args.out/"references.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (args.out/"Review.html").write_text(board,encoding="utf-8")
    print(json.dumps({k:report[k] for k in ("counts","coverage","unavailable","sources")},ensure_ascii=False))
    print(args.out/"Review.html")
    if unavailable or report["counts"].get("invalid") or not (report["items"] or templates): return 2
    return 0

def render(report):
    def e(s): return escape(str(s),quote=True)
    def a(url,label):
        return f'<a href="{e(url)}" target="_blank" rel="noreferrer noopener">{e(label)} ↗</a>'
    def note(msg):
        return '<p class="note">'+e(msg)+'</p>'
    items=report["items"]
    c=Counter(report["counts"])
    def link(n):
        i=items[n]
        return a(i["links"][0],i["title"])
    def card(i):
        day=("≈ " if i["estimated"] else "")+(i["date"] or "Undated")
        cues=" ".join(a(u,f"Cue {j}") for j,u in enumerate(i["links"][1:],2))
        source=e(i["source"])
        return (f'<article data-source="{source}"><small>{source} · {e(day)}</small>'
                f'<h3>{a(i["links"][0],i["title"])}</h3>{cues}'
                +note(" · ".join(filter(None,[i["channel"],*i["checks"]])))
                +'<div class="tag">'+e(" / ".join(i["topics"]+i["moments"]))+'</div></article>')
    blocks=[]
    if report["unavailable"]:
        blocks.append(note("Unavailable · "+" / ".join(report["unavailable"])))
    if c["title_limit"]:
        blocks.append(note("Title comparisons skipped for more than 1,000 links."))
    blocks.append(note("   /   ".join(report["coverage"])))
    blocks.append(note(f'{c["rows"]} input rows · {c["merged"]} repeat links · {c["outside"]} outside the window · {c["invalid"]} invalid · {c["estimated"]} dates estimated · {c["undated"]} undated'))
    blocks.append(note("≈ means the upload date is approximate. Undated links are background only. The archive includes previously collected leads. A title or caption cannot verify the timing of a joke."))
    for name,ids in report["moments"].items():
        if len(ids)<2:continue
        blocks.append(f'<details open><summary>{e(name)} · {len(ids)} links</summary><p>Grouped by the supplied moment label. Compare what happens after the line.</p><ol>'+''.join(f'<li>{link(n)}</li>' for n in ids)+'</ol></details>')
    if report["possible"]:
        blocks.append(f'<details><summary>Similar titles · {len(report["possible"])} pairs to check</summary><ol>'+''.join(f'<li>{link(i)} · {link(j)}</li>' for i,j in report["possible"])+'</ol></details>')
    options=''.join(f'<option value="{e(s)}">{e(s)} ({n})</option>' for s,n in report["sources"].items())
    if report["templates"]:
        blocks.append('<details><summary>Imgflip · Top New templates</summary><p>Snapshot of one template site. Instagram popularity is unmeasured.</p><ul>'+''.join('<li>'+a(t["url"],t["name"])+'</li>' for t in report["templates"])+'</ul></details>')
    forms=defaultdict(list)
    for r in CATALOG: forms[r["pattern"]].append(r)
    catalog=''.join(f'<details><summary>{e(k)} · {len(v)}</summary><ul>'+''.join('<li><b>'+e(r["name"])+'</b> · '+e(r["best"])+'</li>' for r in v)+'</ul></details>' for k,v in forms.items())
    fields=dict(WINDOW=e(report["start"]+' — '+report["end"]),COUNT=str(len(items)),INFO=''.join(blocks),
                OPTIONS=options,CARDS=''.join(map(card,items)),CATALOG=catalog)
    raw=(ROOT/"references/board.html").read_text(encoding="utf-8")
    return re.sub(r"@@([A-Z]+)@@",lambda m:fields[m[1]],raw)

if __name__=="__main__":
    raise SystemExit(run())
