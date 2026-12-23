import contextlib,io,json,sys,tempfile,unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch
import meme as m

ASOF=date(2026,12,21)
def row(url="https://youtu.be/0123456789a",**kw):
    return dict(URL=url,Title="A very specific public edit",**kw)

class MemeResearch(unittest.TestCase):
    def test_youtube_cues(self):
        a=m.group([row(),row("https://www.youtube.com/watch?v=0123456789a&t=82s&si=hidden"),
                   row("https://youtube.com/shorts/0123456789a?feature=share")],ASOF,30)
        self.assertEqual((len(a["items"]),a["counts"]["merged"],len(a["items"][0]["links"])),(1,2,2))
        self.assertNotIn("hidden",str(a))
    def test_date_boundary(self):
        a=m.group([row(Date="2026-11-21"),row(Date="2026-11-22"),row(Date="2026-12-22"),row("https://example.org/2")],ASOF,30)
        self.assertEqual((a["counts"]["outside"],a["counts"]["undated"],a["counts"]["unique"]),(2,1,2))
    def test_identity(self):
        self.assertEqual(m.canonical("https://twitter.com/user/status/123?s=2"),m.canonical("https://x.com/user/status/123"))
        self.assertEqual(m.canonical("https://instagram.com/reel/Abc/?igsh=x"),m.canonical("https://www.instagram.com/p/Abc/"))
        self.assertNotEqual(m.canonical("https://example.org/a?id=5"),m.canonical("https://example.org/a?id=6"))
    def test_same_moment_keeps_two_edits(self):
        a=m.group([row(Moment="A"),row("https://example.org/a",Moment="A")],ASOF,30)
        self.assertEqual(a["possible"],[[0,1]])
        self.assertEqual(a["moments"],{"A":[0,1]})
        self.assertEqual(a["counts"]["unique"],2)
    def test_safe(self):
        rows=[row("javascript:alert(1)"),row("https://instagram.com/saved/private"),row("https://id:pass@example.com/a"),
              row("https://example.org/start?token=xx",Topic="<img src=x>")]
        a=m.group(rows,ASOF,30)
        self.assertEqual(a["counts"]["invalid"],3)
        a.update(templates=[],unavailable=[],coverage=[])
        h=m.render(a)
        self.assertNotIn("<img src=x>",h)
        self.assertNotIn("token=xx",h)
        self.assertNotIn("@@",h)
    def test_index(self):
        self.assertEqual(len(set(r['id'] for r in m.CATALOG)),207)
        self.assertEqual(len(m.formats('escalation')),10)
    def test_no_network_on_import_and_existing_output(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"a.csv").write_text("URL,Title\nhttps://example.com/a,Something\n")
            with patch.object(sys,"argv",["meme","review","--index",str(root/"a.csv"),"--out",str(root/"out")]),patch.object(m,"command",side_effect=AssertionError),contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(m.run(),0)
                with self.assertRaises(SystemExit):m.run()
    def test_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.object(sys,"argv",["meme","review","--imgflip","--out",d+"/new"]),patch.object(m,"command",return_value="Access denied"),contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(m.run(),2)
                self.assertTrue(json.loads(Path(d+"/new/references.json").read_text())["unavailable"])
    def test_exact_date_preferred(self):
        a=m.group([row(Date="2026-12-07",Approximate=True),row(Date="2026-12-10")],ASOF,30)
        self.assertEqual(a["items"][0]["date"],"2026-12-10")
        self.assertFalse(a["items"][0]["estimated"])
if __name__=="__main__":
    unittest.main()
