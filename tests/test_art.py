"""Art direction regression tests. No image generation or network calls."""
import sys,tempfile,unittest,argparse,shutil
from pathlib import Path
K=Path(__file__).resolve().parents[1]/".dsh/skills/tweezer-design"
sys.path.insert(0,str(K/"scripts"))
import art,workflow,studio
from studio import read,save

class ArtTests(unittest.TestCase):
    def setUp(self):
        self.case=K/"assets/cases/kanagawa"
        self.b=read(self.case/"straight.json")
        self.v=self.b["variants"][0]
        self.crest,self.peak=self.v["layers"]

    def test_recognized_prompt_exact(self):
        result=art.validate(self.b,[])
        self.assertEqual(len(result),6)
        self.assertEqual(result[0]["prompt"],(self.case/"approved.txt").read_text(encoding="utf8").strip())
        for x in result:
            if x["id"]=="crest":
                self.assertNotRegex(x["prompt"].lower(),"mountain|fuji|富士|供应商")
            else:
                self.assertNotRegex(x["prompt"].lower(),"wave|浪冠|白墨")

    def test_global_context_never_leaks(self):
        self.b["product"]["craft"]="供应商未确认，finish=flat"
        self.b["surface"]["omit"]="先删掉所有细节"
        self.v["layers"][0]["join"]="保持 25 像素"
        self.v["focus"]="A narrative with a distant Fuji and a boat"
        self.assertNotIn("供应商",art.concept(self.b,self.v))
        self.assertNotIn("boat",art.asset(self.v,self.crest))
        self.assertNotIn("25",art.asset(self.v,self.crest))
        self.assertNotIn("删掉",art.asset(self.v,self.crest))

    def test_forbidden_even_if_negated(self):
        self.crest["illustration"]["avoid"]+=" No Mount Fuji."
        with self.assertRaisesRegex(ValueError,"专属词"):
            art.validate(self.b,[])

    def test_lock(self):
        self.crest["illustration"]["quality"]="generic icon"
        with self.assertRaisesRegex(ValueError,"认可提示词"):
            art.validate(self.b,[])

    def test_technical_noise(self):
        self.peak["illustration"]["composition"]+=" 125 px"
        with self.assertRaisesRegex(ValueError,"技术字段"):
            art.validate(self.b,[])

    def test_direction_first(self):
        a=self.b["art"]
        a["selected"]=""
        self.assertEqual(3,len(art.explore(self.b,[])["routes"]))
        a["selected"]="D3"
        with self.assertRaisesRegex(ValueError,"其他艺术方向"):
            art.validate(self.b,[])
        x,y=a["routes"][:2]
        y.update(medium=x["medium"],mark=x["mark"])
        with self.assertRaisesRegex(ValueError,"换色"):
            art.research(self.b,[])

    def test_nonmarine(self):
        b=read(K/"assets/demo/lantern.json")
        self.assertEqual(art.explore(b,[])["source_status"],"hypothesis_only")
        for row in art.validate(b,[]):
            self.assertNotRegex(row["prompt"],"富士|浪花|暖米白|靛青|inkscape")

    def test_new_and_legacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            j=Path(tmp)/"job"
            workflow.start(argparse.Namespace(job=j,theme="纸灯",model="golden-feather",ref=[]))
            shutil.copyfile(K/"assets/demo/complete.json",j/"brief.json")
            with self.assertRaisesRegex(ValueError,"需填艺术卡"):
                workflow.validate(j)
            m=read(j/"input.json")
            m.pop("workflow")
            save(j/"input.json",m)
            workflow.preview(j)
            self.assertEqual(len(workflow.plans(j)[3]),3)

    def test_no_side_effects(self):
        with tempfile.TemporaryDirectory() as tmp:
            j=Path(tmp)/"test"
            workflow.start(argparse.Namespace(job=j,theme="神奈川",model="straight",ref=[]))
            # Exact replay of the historical, pre-unity locked prompt.
            save(j/"input.json",dict(read(j/"input.json"),workflow="0.6.0"))
            save(j/"brief.json",self.b)
            workflow.preview(j)
            _,_,d,_=workflow.plans(j)
            rows=read(d/"layers-preview.json")
            self.assertFalse((d/"requests").exists())
            rows["layers"][0]["prompt"]="mutated"
            save(d/"layers-preview.json",rows)
            with self.assertRaisesRegex(ValueError,"分层预览已变动"):
                workflow.plans(j)

if __name__=="__main__":unittest.main(verbosity=2)
