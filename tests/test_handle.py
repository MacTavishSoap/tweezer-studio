"""Template-wide layout checks. No model calls."""
from test_flow import S,read
from unittest import TestCase
import art,handle
from registered import MODELS,box_in_window


class Handle(TestCase):
    def test_limits(self):
        for name, box, end in [
            ("straight",[478,376,110,19],930),
            ("dolphin",[420,540,118,28],927),
            ("golden-feather",[342,701,100,14],928)
        ]:
            self.assertTrue(box_in_window(box,MODELS[name]["window"]))
            self.assertEqual(handle.limit(name,10),end)
            layer=dict(id="test",box=[end-50,box[1],50,10])
            handle.check_boxes(name,10,[layer])
            layer["box"][2]+=1
            with self.assertRaisesRegex(ValueError,"LOGO_CLEAR"):
                handle.check_boxes(name,10,[layer])
            handle.check_boxes(name,0,[layer])

    def test_bad_input(self):
        for pct in (-1,None,False,101,90,float("nan")):
            with self.assertRaises(ValueError):
                handle.limit("straight",pct)

    def test_compiler(self):
        b=read(S/"assets/cases/kanagawa/straight.json")
        v=b["variants"][0]
        self.assertNotIn("final 10%",art.concept(b,v,"straight"))
        b["tail_clear_pct"]=10
        for layer in v["layers"]:
            layer["box"]=[500,370,150,25]
        prompt=art.concept(b,v,"straight")
        self.assertIn("final 10%",prompt)
        self.assertIn("straight taper",prompt)
        v["layers"][-1]["box"]=[900,370,55,25]
        with self.assertRaisesRegex(ValueError,"LOGO_CLEAR"):
            art.concept(b,v,"straight")
