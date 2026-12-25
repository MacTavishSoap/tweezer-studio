"""Offline regression cases. Fixture observations are never customer responses."""
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import shutil
from test_flow import S, flow, read, save
import critique
import studio
import workflow as wf
import finish


def unified():
    return dict(hierarchy="clear",small_view="warm opening between folds",competition="outer corner stays faint",
                composition="integrated",value="coherent",hand="consistent",necessity="earned",
                remains="a diagonal crease",bright_edge="small open seam in grey",
                mark_match="short parallel strokes",deletion="a second corner would hide the gap")


class Critique(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.j = j = Path(tmp.name) / "job"
        wf.start(Namespace(job=j, theme="纸灯夜行", model="golden-feather", ref=[]))
        self.b = read(S / "assets/demo/lantern.json")
        self.b["profile"].update(planner="offline", provider="fixture", renderer="fixture", alpha_output=True)

    def preview(self):
        save(self.j / "brief.json", self.b)
        wf.preview(self.j)
        self.d = wf.plans(self.j)[2]
        self.path = self.d / "precheck/A.json"
        return read(self.path)

    def clear(self, p):
        p["challenge"]={"at_risk":"thin crease may merge","alternative":"omit marker for a second opening","contact":"fold edge steps into ground"}
        p.update(reviewer="fixture", reads_as="灯", evidence="亮暗面相接", decision="clear")
        save(self.path, p)

    def fixture(self, name, asset):
        wf.ticket(self.j, name)
        task, _ = wf.task_info(self.j, name)
        shutil.copyfile(S / "assets" / (asset + ".png"), self.j / task["output"])
        wf.receipt(self.j, name, Namespace(actual="fixture", seed=None, version=None, revised=None))

    def submitted(self):
        self.clear(self.preview())
        self.fixture("A", "ink")
        self.form = self.d / "reviews/A.json"
        f = read(self.form)
        f.update(viewer="fixture", looked_at_image=True, decision="accept", next_change="fixture",
                 scores=dict.fromkeys(f["scores"], 5), evidence=dict.fromkeys(f["evidence"], "fixture"))
        f["perception"].update(reads_as="透纸的折痕", match="aligned", appeal="candidate",
                               reason_to_choose="宽窄亮缝", substitute="普通纯色", template="plausible",
                               template_evidence="亮缝在中段")
        f["unity"]=unified()
        save(self.form, f)
        return f

    def test_no_receipt_for_unchecked_scale(self):
        p=self.preview()
        self.clear(p)
        del p["challenge"]["at_risk"]
        save(self.path,p)
        with self.assertRaisesRegex(ValueError,"at_risk"):
            wf.ticket(self.j,"A")

    def test_small_read_is_a_separate_gate(self):
        f=self.submitted()
        self.assertEqual(wf.review(self.j,"A")["decision"],"accept")
        for reason in ["lost","competing","uncertain"]:
            f["unity"]["hierarchy"]=reason
            save(self.form,f)
            self.assertEqual(wf.review(self.j,"A")["decision"],"revise")
        small=self.form.with_suffix(".small.png")
        self.assertEqual(studio.pic(small)[0],520)
        small.unlink()
        with self.assertRaisesRegex(ValueError,"概念缩图"):
            wf.review(self.j,"A")

    def test_repeat_keeps_rhythm_and_omits_private_cues(self):
        t = self.b["translation"]
        t.update(mode="repeat", misread="DECOY-HIDDEN", risk_cues=["secret1", "secret2"])
        with self.assertRaisesRegex(ValueError, "variations"):
            self.preview()
        t["variations"].append("turn the last crease")
        layer = self.b["variants"][0]["layers"][0]
        layer["box"] = [550, 701, 180, 19]
        self.preview()
        concept = read(self.d / "concepts.json")["tasks"][0]["prompt"]
        self.assertIn("turn the last crease", concept)
        self.assertNotIn(self.b["theme"], concept)
        self.assertEqual(concept.count(layer["draw"]), 1)
        for x in ("DECOY-HIDDEN", "secret1", "secret2"):
            self.assertNotIn(x, concept)
        prompt = read(self.d / "layers-preview.json")["layers"][0]["prompt"]
        self.assertIn("Carry the chosen rhythm", prompt)
        self.assertNotIn("focal mass", prompt)

    def test_registered_axis_is_bound_to_the_review(self):
        f = self.submitted()
        self.assertEqual(f["layout_reference"]["window_pct"], [29.0, 99.0])
        ref = critique.axis_reference(studio.MODELS["straight"], {"layers": []})
        self.assertEqual(ref["window_pct"][0], 41.5)
        f["layout_reference"]["window_pct"][0] = 0
        save(self.form, f)
        with self.assertRaisesRegex(ValueError, "原模板对照"):
            wf.review(self.j, "A", True)

    def test_pleats_translate_the_relationship(self):
        self.b = read(S / "assets/demo/pleats.json")
        self.preview()
        _, _, d, tasks = wf.plans(self.j)
        rows = read(d / "layers-preview.json")["layers"]
        self.assertEqual([len([r for r in rows if r["variant"] == name]) for name in "ABC"],
                         [1, 2, 1])
        for item in [*tasks, *rows]:
            self.assertNotRegex(item["prompt"], "百褶裙|服装|衣物|防滑斜杠|神奈川|贝壳")
            self.assertRegex(item["prompt"], "杏色|浅杏")
        self.assertFalse((d / "requests").exists())

    def test_scans_are_local(self):
        cues = ["fan", "瓣", "radial"]
        self.assertEqual(critique.hits("fantasy\nAVOID\nfan radial\nOUTPUT\n透明底", cues), [])
        self.assertEqual(critique.hits("ＦＡＮ 瓣\nAVOID\nradial\nWHOLE OBJECT\nface", cues), cues[:2])
        concept = dict(variant="A", prompt="fan")
        layers = [dict(id="a", variant="A", prompt="radial"),
                  dict(id="b", variant="B", prompt="radial fan")]
        self.b["translation"]["risk_cues"] = cues
        self.assertEqual(critique.forecast(self.b, concept, layers, "k")["warnings"], [])
        layers[0]["prompt"] += " fan"
        self.assertEqual(critique.forecast(self.b, concept, layers, "k")["warnings"], ["a"])

    def test_no_ticket_without_bound_precheck(self):
        self.b["translation"]["risk_cues"] = ["折痕", "蜷着"]
        p = self.preview()
        self.assertIn("concept", p["inspection"]["warnings"])
        with self.assertRaisesRegex(ValueError, "预审"):
            wf.ticket(self.j, "A")
        self.clear(p)
        with self.assertRaisesRegex(ValueError, "why_safe"):
            wf.ticket(self.j, "A")
        p["why_safe"] = "局部收口留有开缝"
        p["reads_as"] = self.b["translation"]["misread"]
        save(self.path, p)
        with self.assertRaisesRegex(ValueError, "误读"):
            wf.ticket(self.j, "A")
        self.clear(p)
        self.assertEqual(self.preview(), p)
        with self.assertRaisesRegex(ValueError, "预审"):
            wf.ticket(self.j, "B")
        self.assertFalse((self.d / "requests").exists())
        wf.ticket(self.j, "A")
        p["reviewer"] = "changed"
        save(self.path, p)
        with self.assertRaisesRegex(ValueError, "请求内容"):
            wf.receipt(self.j, "A")

    def test_high_score_cannot_override_misread(self):
        f = self.submitted()
        for update in (dict(match="misread"), dict(match="unclear"), dict(appeal="uncertain"),
                       dict(appeal="weak"), dict(template="infeasible"),
                       dict(reads_as="很像" + self.b["translation"]["misread"])):
            save(self.form, dict(f, perception={**f["perception"], **update}))
            result = wf.review(self.j, "A")
            self.assertEqual((result["weighted"], result["reviewer_decision"], result["decision"]),
                             (100, "accept", "revise"))
            with self.assertRaisesRegex(ValueError, "不能选择"):
                wf.review(self.j, "A", True)
        f["scores"]["appeal"] = 1
        save(self.form, f)
        flow("feedback", self.j, "A", "keep", "--evidence", "test keep")
        self.assertEqual(wf.review(self.j, "A")["decision"], "revise")

    def test_late_feedback_blocks_layer_and_recorded_pack(self):
        self.submitted()
        j = self.j
        result = wf.review(j, "A", True)
        self.assertEqual(result["user_decision"], "unknown")
        studio.choose(j, "A", "fixture")
        save(j / "selected-review.json", result)
        self.fixture("lantern", "vine")
        d = j / "trial"
        d.mkdir()
        args = Namespace(layout=None, from_job=j, theme="", main=None, pattern=None, accent=None,
                         demo=False, box=None, turn=None, model=None, use=["lantern"], colors=None)
        with patch.object(finish, "BASE", j / "no-demo-assets"):
            plan = finish.prepare(args, d)
        self.assertEqual(plan["possible_misread"], self.b["translation"]["misread"])
        save(d / "source-job.local.json", dict(path=str(j)))
        finish.check_source(d, plan)
        flow("feedback", j, "A", "revise", "--evidence", "fixture revision")
        self.assertEqual(wf.review(j, "A")["decision"], "revise")
        with self.assertRaisesRegex(ValueError, "用户要求"):
            wf.ticket(j, "tag")
        with self.assertRaisesRegex(ValueError, "用户要求"):
            finish.check_source(d, plan, source=j)
        flow("feedback", j, "A", "reject", "--evidence", "fixture rejection")
        self.assertEqual(wf.review(j, "A")["decision"], "reject")
        flow("feedback", j, "A", "keep", "--evidence", "fixture reconsideration")
        self.assertEqual(wf.review(j, "A", True)["feedback_count"], 3)
        with self.assertRaisesRegex(ValueError, "已选评审"):
            wf.selection(j)
        save(j / "selected-review.json", wf.review(j, "A", True))
        with self.assertRaisesRegex(ValueError, "重新 compare"):
            finish.check_source(d, plan)

    def test_legacy_05_stays_readable(self):
        m = read(self.j / "input.json")
        m["workflow"] = "0.5.0"
        save(self.j / "input.json", m)
        self.b.pop("translation")
        save(self.j / "brief.json", self.b)
        wf.preview(self.j)
        self.fixture("A", "ink")
        self.assertNotIn("perception", read(next(self.j.glob("plans/*/reviews/A.json"))))
        flow("feedback", self.j, "A", "reject", "--evidence", "fixture", bad="v0.6")
