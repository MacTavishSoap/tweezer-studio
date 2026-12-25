"""Offline regression checks for DSH unity. No image or provider calls."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from argparse import Namespace
from unittest.mock import patch
from test_flow import S,read,save
from test_critique import unified
import art,critique,studio,workflow,unity,finish


class Direction(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.j=Path(tmp.name)/"design"
        workflow.start(Namespace(job=self.j,theme="纸灯夜行",model="golden-feather",ref=[]))
        self.b=read(S/"assets/demo/lantern.json")

    def plan(self,b):
        save(self.j/"brief.json",b)
        workflow.preview(self.j)
        return workflow.plans(self.j)[2:]

    def test_same_language_reaches_each_layer(self):
        b=self.b
        b["surface"]["tail"]="#304050"
        b["variants"][0]["structure"].update(without_focus="hidden-test",omit="hidden-counter")
        path,concepts=self.plan(b)
        layers=read(path/"layers-preview.json")["layers"]
        for x in [*concepts,*layers]:
            self.assertIn(unity.shared(b),x["prompt"])
            self.assertNotRegex(x["prompt"],"hidden-test|hidden-counter|蝴蝶|暗花|杏花|孔雀青")
        self.assertIn("#304050",layers[0]["prompt"])
        self.assertNotIn("纸签",layers[0]["prompt"])
        self.assertNotIn("提灯",layers[1]["prompt"])
        self.assertIn(b["variants"][0]["layers"][0]["binding"],layers[0]["prompt"])
        task=concepts[0]
        (self.j/task["output"]).write_bytes((S/"assets/vine.png").read_bytes())
        chosen=studio.choose(self.j,"A","fixture",write=False)
        self.assertEqual(chosen["tasks"][0]["prompt"],layers[0]["prompt"])
        pre=read(path/"precheck/A.json")
        pre.update(reviewer="fixture",decision="clear",reads_as="bright arc",evidence="angled")
        with self.assertRaisesRegex(ValueError,"challenge"):
            critique.precheck(pre,pre["inspection"])

    def test_no_theme_recipe_or_layer_quota(self):
        b=read(S/"assets/demo/pleats.json")
        path,concepts=self.plan(b)
        rows=read(path/"layers-preview.json")["layers"]
        self.assertEqual([1,2,1],[sum(row["variant"]==k for row in rows) for k in "ABC"])
        for row in [*rows,*concepts]:
            self.assertEqual(critique.hits(row["prompt"],["gradient","butterfly","渐变","花瓣","蝴蝶","暗纹","珊瑚红"]),[])
            self.assertIn(b["unity"]["edges"],row["prompt"])

    def test_record_grooves_support_open_rest(self):
        j=self.j.parent/"record"
        workflow.start(Namespace(job=j,theme="黑胶切分",model="dolphin",ref=[]))
        b=read(S/"assets/demo/jazz.json")
        save(j/"brief.json",b)
        workflow.preview(j)
        _,_,path,concepts=workflow.plans(j)
        self.assertIsNone(b["surface"]["tail"])
        rows=read(path/"layers-preview.json")["layers"]
        self.assertEqual(len(rows),4)
        for item in [*concepts,*rows]:
            self.assertIn("朱橙",item["prompt"])
            self.assertEqual(critique.hits(item["prompt"],["渐变","蝴蝶","暗纹","杏花","gradient"]),[])
            self.assertNotIn("One connected visual gesture",item["prompt"])

    def test_unity_required_and_bound(self):
        self.assertEqual(read(self.j/"input.json")["workflow"],"0.8.0")
        b=self.b
        with self.assertRaisesRegex(ValueError,"unity"):
            self.plan({k:v for k,v in b.items() if k!="unity"})
        with self.assertRaisesRegex(ValueError,"专属词"):
            self.plan(dict(b,unity=dict(b["unity"],marks="加入纸签的线条")))
        for v in b["variants"]:v["structure"]["carrier"]="换个位置"
        with self.assertRaisesRegex(ValueError,"两种"):
            self.plan(b)

    def test_each_small_read_stays_local(self):
        b=self.b
        path,concepts=self.plan(b)
        layers=read(path/"layers-preview.json")["layers"]
        for v,c in zip(b["variants"],concepts):
            for key in unity.SCALE:
                cue=v["structure"][key]
                self.assertIn(cue,c["prompt"])
                for other in layers+[t for t in concepts if t!=c]:
                    self.assertNotIn(cue,other["prompt"])
        del b["variants"][0]["structure"]["quiet"]
        with self.assertRaisesRegex(ValueError,"quiet"):
            self.plan(b)

    def test_previous_version_preserves_old_contract(self):
        f=self.j/"input.json"
        save(f,dict(read(f),workflow="0.7.0"))
        for v in self.b["variants"]:
            for key in unity.SCALE: del v["structure"][key]
        path,concepts=self.plan(self.b)
        self.assertNotIn("SMALL-SCALE READ",concepts[0]["prompt"])
        self.assertNotIn("at_risk",read(path/"precheck/A.json")["challenge"])
        form=unity.review_form(False)
        self.assertNotIn("hierarchy",form)
        self.assertEqual(unity.blockers({k:unified()[k] for k in form},False),[])

    def test_protected_prompt_unchanged(self):
        case=S/"assets/cases/kanagawa"
        v=read(case/"straight.json")["variants"][0]
        self.assertEqual(art.asset(v,v["layers"][0],True,language="different"),
                         (case/"approved.txt").read_text().strip())

    def test_score_never_rescues_style_mismatch(self):
        p=dict(reads_as="纸",match="aligned",appeal="candidate",reason_to_choose="折痕",substitute="素色",
               template="plausible",template_evidence="fixture")
        for key,fail in (("composition","decal"),("hand","mixed"),("necessity","filler"),
                         ("value","jump"),("value","uncertain")):
            form=dict(unity=dict(unified(),**{key:fail}),perception=p,scores=dict(appeal=5,identity=5))
            result=critique.verdict(dict(weighted=100,decision="accept"),form,[],"箱子",True)
            self.assertEqual("revise",result["decision"])
            self.assertTrue(result["blockers"])

    def test_toggle_is_independent_and_bound(self):
        # Existing demo artwork is used only inside this temporary fixture.
        trial=self.j/"fit"
        trial.mkdir()
        args=Namespace(layout=None,use=None,from_job=None,theme="fixture",main=S/"assets/vine.png",
                       pattern=None,accent=S/"assets/bells.png",demo=False,box=None,
                       turn=None,model="straight",colors=None,tail_clear_pct=10)
        args.reflow="right"
        with patch.object(finish,"BASE",trial/"no-demo-assets"):
            plan=finish.prepare(args,trial)
        save(trial/"fit.json",plan)
        finish.board(trial,plan)
        choice=read(trial/"choice.json")
        self.assertEqual(choice["without_main"],studio.digest(trial/"without-main.png"))
        self.assertNotEqual(choice["comparison"],choice["without_main"])
        base=plan["bases"][0]["color"]
        self.assertIsNotNone(read(trial/"visibility.json")["straight"][base]["luma_delta_srgb"])
        choice.update(model="straight",base=base,why_base="t",why_model="t",graphic="t",pattern="t",
                      accent="t",why_craft="t",observed="t")
        choice["review"].update(viewer="t",first_read="t",connection="t",material="t",accent_decision="t",
                                decision="accept",unity=unified(),perception=dict(reads_as="t",match="aligned",
                                appeal="candidate",reason_to_choose="t",substitute="t"))
        save(trial/"choice.json",choice)
        finish.decision(trial)
        small=trial/"comparison.small.png"
        self.assertEqual(studio.pic(small)[0],520)
        choice["review"]["unity"]["hierarchy"]="lost"
        save(trial/"choice.json",choice)
        with self.assertRaisesRegex(ValueError,"缩图后"):
            finish.decision(trial)
        choice["review"]["unity"]["hierarchy"]="clear"
        save(trial/"choice.json",choice)
        content=small.read_bytes()
        small.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"试排缩图"):
            finish.decision(trial)
        small.write_bytes(content)
        (trial/"without-main.png").unlink()
        with self.assertRaisesRegex(ValueError,"去主层"):
            finish.decision(trial)
