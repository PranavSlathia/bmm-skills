"""Apply studio portrait framing and reveal the matching timing after auditioning."""
import json, shutil
from pathlib import Path

STYLE="""<style>
:root{--bg:#1e1915;--ink:#fff2da;--mute:#e1c7a9;--dim:#b9a189;--rule:#483c32;--lime:#ffc54b}
#rack{max-width:1240px}
main{grid-template-columns:minmax(0,1.25fr) minmax(328px,1fr)}
#frame{aspect-ratio:9/16;width:auto;height:min(calc(100dvh - 268px),1000px);max-width:100%;border-radius:8px}
#identity{white-space:pre-line;line-height:1.65;color:#ffe7c0}
#choices button{min-height:44px;min-width:44px}
#choices button[aria-pressed=true]{color:#241910}
#cueLink{display:block;width:fit-content;margin:14px 0 0;color:var(--mute);font-size:13px}
@media(max-width:980px){main{grid-template-columns:1fr;gap:12px}#frame{height:min(49dvh,148vw);min-height:0}#seekbar{height:51px}#side h1,#sub{display:none}#ab{margin-top:6px}#notes{margin-top:14px}#cueLink{margin-top:12px}}
</style>"""

def personalise(room,cards):
    target=room/'index.html'
    html=target.read_text()
    snippets=[]
    for c in cards:
        lines=c.splitlines()
        snippets.append('\n'.join([lines[0]]+[l for l in lines[2:] if l.startswith(('Source in','Picture ','Complete reference'))]))
    ident="set('identity',a.source+"
    if ident not in html or '</head>' not in html:
        print('Cinetic markup changed. Use the stock player and Instagram.txt.')
        return
    payload=json.dumps(snippets,ensure_ascii=True).replace('<',r'\u003c')
    html=html.replace('</head>',STYLE+'</head>',1)
    html=html.replace(ident,"set('identity',"+payload+"[active%"+str(len(cards))+"]+'\\n'+",1)
    html=html.replace('id="identity" hidden></p>','id="identity" hidden></p><a id="cueLink" href="Instagram.txt" target="_blank" rel="noopener">All source times and credits ↗</a>',1)
    target.write_text(html)
    license=Path(__file__).resolve().parents[2]/'cinetic-studio/LICENSE.txt'
    if license.exists():shutil.copyfile(license,room/'Cinetic-LICENSE.txt')
