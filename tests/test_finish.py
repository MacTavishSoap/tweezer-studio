"""Offline selection, one-piece art, replay and rejection tests."""
import os, unittest, tempfile, shutil
from pathlib import Path
from test_flow import cmd, S, flow, read, save
import finish

class Fit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cwd=Path.cwd()
        cls.tmp=tempfile.TemporaryDirectory()
        os.chdir(cls.tmp.name)
        cmd("preflight","qualify")
    @classmethod
    def tearDownClass(cls):
        os.chdir(cls.cwd)
        cls.tmp.cleanup()

    def test_single(self):
        j=Path("single")
        flow("new",j,"--theme","灯","--model","golden-feather")
        b=read(S/"assets/demo/lantern.json")
        for v in b["variants"]:
            v["layers"]=v["layers"][:1]
            v["single_art_reason"]="灯体已承载火光及穗带，保留外缘负形"
        save(j/"brief.json",b)
        flow("plan",j)
        self.assertEqual(len(read(next(j.glob("plans/*/layers-preview.json")))["layers"]),3)
        for model,boxes in finish.SLOTS.items():
            for box in boxes:self.assertTrue(finish.box_in_window(box,finish.MODELS[model]["window"]))
        cmd("finish","compare","bad","--main",S/"assets/vine.png",bad="内置图")
        cmd("finish","compare","bad","--demo","--model","straight","--box",0,0,10,10,bad="越界")
        self.assertFalse(Path("bad").exists())

    def test_badge(self):
        d=Path("badge")
        cmd("finish","compare",d,"--demo","--model","straight","--box",550,380,92,16)
        c=read(d/"choice.json")
        c.update(model="straight",base=read(d/"fit.json")["bases"][0]["color"],why_base="a",why_model="b",
                 graphic="a",pattern="b",accent="c",why_craft="f",observed="a")
        save(d/"choice.json",c)
        cmd("finish","pack",d,"not-allowed",bad="TOO_SMALL")
        self.assertFalse(Path("not-allowed").exists())

    def test_fit(self):
        d=Path("trial")
        cmd("finish","compare",d,"--demo","--tails","#DADFF0","#EDEADD","#FAF6F0")
        plan=read(d/"fit.json")
        self.assertEqual((len(plan["models"]),len(plan["bases"])),(3,3))
        cmd("finish","pack",d,"out",bad="实看")
        c=read(d/"choice.json")
        c.update(model="straight",base=plan["bases"][0]["color"],why_base="暖色衬底",why_model="柄部留白",
                 graphic="单枝",pattern="不加",accent="不用",why_craft="只标位置",observed="测试用图",
                 craft="spot-review",targets=["absent"])
        save(d/"choice.json",c)
        cmd("finish","pack",d,"out",bad="工艺对象")
        c["targets"]=["main"]
        save(d/"choice.json",c)
        cmd("finish","pack",d,"out",bad="accept")
        c["review"].update(viewer="offline fixture",first_read="test",connection="test",material="test",
                           accent_decision="test",decision="accept")
        p=c["review"]["perception"]
        p.update(reads_as="fixture",match="misread",appeal="candidate",
                 reason_to_choose="detail",substitute="plain")
        save(d/"choice.json",c)
        cmd("finish","pack",d,"out",bad="主体误读")
        p.update(match="aligned",appeal="uncertain")
        save(d/"choice.json",c)
        cmd("finish","pack",d,"out",bad="选购理由")
        p.update(appeal="candidate")
        save(d/"choice.json",c)
        cmd("finish","pack",d,"out",bad="review.unity")
        from test_critique import unified
        c["review"]["unity"]=dict(unified(),value="jump")
        save(d/"choice.json",c)
        cmd("finish","pack",d,"out",bad="亮暗关系脱节")
        c["review"]["unity"]=unified()
        save(d/"choice.json",c)
        cmd("finish","pack",d,"out")
        self.assertIn("linearGradient",Path("out/master.svg").read_text(encoding="utf-8"))
        self.assertFalse(read(Path("out/whole-check.json"))["issues"])
        self.assertTrue(Path("out/process/target-td-art-main.png").is_file())
        self.assertIn("AUDIT_MATCH",cmd("finish","audit",d,"out"))
        (d/"comparison.png").write_bytes(b"bad")
        cmd("finish","pack",d,"other",bad="对比图已改")
        Path("out/plates/00-td-ground.png").unlink()
        flow("verify","out",bad="文件缺失")

if __name__=="__main__":unittest.main(verbosity=2)
