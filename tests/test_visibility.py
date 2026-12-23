"""Offline composition tests. Optional local preview never enters the repository."""
import unittest,os
from pathlib import Path
from test_flow import S,read
import visibility as vis
import finish,art

class Visibility(unittest.TestCase):
    def test_rejected_spacing(self):
        sample={"active_px":119,"strong_pct":2.0,"active_pct":21.8,"ink_pct":3.69,
                "gap_px":185,"issues":["TOO_SMALL","DISCONNECTED"]}
        choice=dict(comparison="x",base="#171815",model="straight")
        with self.assertRaisesRegex(ValueError,"RECOMPOSE"):vis.enforce(sample,choice)
        choice.update(exception=dict(board="other",model="straight",base="#171815",approval="fixture",reason="test"))
        with self.assertRaisesRegex(ValueError,"DISCONNECTED"):vis.enforce(sample,choice)
        choice["exception"]["board"]="x"
        vis.enforce(sample,choice)
        with self.assertRaisesRegex(ValueError,"RECOMPOSE"):vis.enforce(dict(sample,active_px=0),choice)

    @unittest.skipUnless(os.getenv("TWEEZER_REJECTED_PROOF"),"optional local image")
    def test_actual(self):
        r=vis.inspect_file(Path(os.environ["TWEEZER_REJECTED_PROOF"]),"straight","#171815",(65,344))
        self.assertEqual(r["issues"],["TOO_SMALL","DISCONNECTED"])
        self.assertTrue(16<r["active_pct"]<26 and r["gap_px"]>160)

    def test_reflow(self):
        for model in finish.MODELS:
            for side in ["left","right"]:
                for r in [.6,2.5,10,25]:
                    layers=[dict(id="x",role="graphic",aspect=r),dict(id="y",role="accent",aspect=1.25),
                            dict(id="flow",role="pattern",aspect=8.)]
                    finish.cluster(layers,model,"x",side)
                    for layer in layers:
                        x,y,w,h=layer["box"]
                        self.assertAlmostEqual(w/h,layer["aspect"],places=3)
                    self.assertEqual(layers[0]["box"][0]<layers[2]["box"][0],side=="left")
    def test_brief(self):
        case=S/"assets/cases/kanagawa"
        b=read(case/"straight.json")
        v=b["variants"][0]
        self.assertIn("WHOLE OBJECT",art.concept(b,v,"straight"))
        self.assertNotIn("WHOLE OBJECT",art.concept(b,v))
        a,p=v["layers"]
        self.assertEqual(art.asset(v,a,True),(case/"approved.txt").read_text(encoding="utf8").strip())
        self.assertIn("Visible painted silhouette",art.asset(v,p,True))
        self.assertNotIn("Visible painted silhouette",art.asset(v,p,False))

if __name__=="__main__":unittest.main(verbosity=2)
