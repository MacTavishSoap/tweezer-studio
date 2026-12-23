"""Offline gate tests. Use existing images as mock replies, never contact a model."""
from pathlib import Path
import os,sys,shutil,tempfile,subprocess,json,unittest
from unittest.mock import patch
S=Path(__file__).resolve().parents[1]/".dsh/skills/tweezer-design"
sys.path.insert(0,str(S/"scripts"))
import workflow,preflight,studio
from studio import save,read
def cmd(script,*args,bad=None,env=None):
    r=subprocess.run([sys.executable,str(S/"scripts"/(script+".py")),*map(str,args)],capture_output=True,
           text=True,encoding="utf8",env={**os.environ,"PYTHONUTF8":"1","PYTHONDONTWRITEBYTECODE":"1",**(env or {})})
    if bad:
        assert r.returncode and bad in r.stdout+r.stderr,(args,r.stdout,r.stderr)
    else:
        assert r.returncode==0,(args,r.stdout,r.stderr)
    return r.stdout

def flow(*args,**kwargs):return cmd("workflow",*args,**kwargs)

class Offline(unittest.TestCase):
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

    def job(self):
        j=Path(self._testMethodName).resolve()
        flow("new",j,"--theme","纸灯夜行","--model","golden-feather")
        shutil.copyfile(S/"assets/demo/lantern.json",j/"brief.json")
        return j

    def test_blocked(self):
        for key in ("INKSCAPE_BIN","MAGICK_BIN"):
            cmd("preflight","doctor",env={key:"/nonexistent/tool"},bad="BAD_PATH")
        with patch("toolchain.shutil.which",return_value=None),patch("toolchain.Path.is_file",return_value=False):
            self.assertEqual(preflight.inspect("magick")["status"],"MISSING")
        with patch("preflight.platform.system",return_value="Windows"):
            self.assertEqual(preflight.installer("inkscape")[3],"Inkscape.Inkscape")
        with patch("preflight.subprocess.check_output",return_value=b"Inkscape 1.2"):
            self.assertEqual(preflight.inspect("inkscape")["status"],"VERSION_MISMATCH")

    def test_offline_plan(self):
        j=self.job()
        flow("plan",j)
        flow("ticket",j,"A",bad="实际工具")
        flow("ticket",j,"A",env={"MAGICK_BIN":"/nonexistent/tool"},bad="BAD_PATH")
        b=read(j/"brief.json")
        b["profile"].update(planner="fixture",provider="fixture")
        save(j/"brief.json",b)
        flow("plan",j)
        flow("ticket",j,"A",bad="透明输出未验证")
        b["variants"][0]["layers"].pop()
        save(j/"brief.json",b)
        flow("plan",j,bad="辅助素材")
        (j/"base.svg").write_bytes(b"changed")
        flow("plan",j,bad="锁定输入")
        self.assertFalse(list(j.glob("plans/*/requests/*.json")))

    def test_handoff(self):
        j=self.job()
        # The old fixed-colour builder stays available to replay existing 0.4 projects.
        m=read(j/"input.json")
        m["workflow"]="0.4.0"
        save(j/"input.json",m)
        b=read(j/"brief.json")
        b["profile"].update(planner="offline-test",provider="fixture",renderer="fixture",alpha_output=True)
        b["surface"]["finish"]="spot-review"
        for v in b["variants"]:v["finish_on"]=[v["layers"][0]["id"]]
        save(j/"brief.json",b)
        flow("plan",j)
        for name,image in [("A","ink"),("lantern","vine"),("tag","bells")]:
            path=Path(flow("ticket",j,name).strip().split("未调用模型 ")[-1])
            flow("ticket",j,name,bad="已有未结")
            target=j/read(path)["output"]
            shutil.copyfile(S/"assets"/(image+".png"),target)
            flow("record",j,name,"--actual","wrong",bad="静默换模型")
            flow("record",j,name,"--actual","fixture")
            if name=="A":
                path=next(j.glob("plans/*/reviews/A.json"))
                form=read(path)
                flow("select",j,"A","--reason","未完成",bad="未实看")
                form.update(viewer="offline-fixture",looked_at_image=True,decision="reject",next_change="测试退回",
                            scores=dict.fromkeys(form["scores"],4),evidence=dict.fromkeys(form["evidence"],"仅模拟评审输入"))
                save(path,form)
                flow("select",j,"A","--reason","未通过",bad="全部退回")
                form.update(decision="accept",engineering_notes="分辨率问题不影响审美分")
                save(path,form)
                self.assertEqual(json.loads(flow("review",j,"A"))["weighted"],80)
                flow("select",j,"A","--reason","仅离线测试")
                form["decision"]="revise"
                save(path,form)
                flow("ticket",j,"lantern",bad="全部退回")
                form["decision"]="accept"
                save(path,form)
        import finish, argparse
        with patch.object(finish,"BASE",j/"no-demo-assets"):
            trial=j/"trial"
            trial.mkdir()
            args=argparse.Namespace(layout=None,from_job=j,theme="",main=None,pattern=None,accent=None,
                demo=False,box=None,turn=None,model=None,use=["lantern"],colors=None)
            fit=finish.prepare(args,trial)
            self.assertEqual(fit["omitted"],["tag"])
            self.assertEqual(fit["assets"]["lantern"]["sha256"],fit["receipts"]["lantern"]["asset"])
        out=j/"out"
        with self.assertRaisesRegex(ValueError,"内置样图"):
            workflow.pack(j,out,preflight.require())
        # Only the test fixture path may contain demo art. Leave the production rejection intact.
        with patch.object(studio,"BASE",j/"no-demo-assets"):
            workflow.pack(j,out,preflight.require())
            workflow.audit(j,out,preflight.require())
        flow("verify",out)
        self.assertTrue((out/"process/target-td-art-lantern.png").is_file())
        self.assertEqual(len(list((out/"art").glob("*.png"))),2)
        (out/"art/lantern.png").unlink()
        flow("verify",out,bad="文件缺失")
        shutil.copyfile(S/"assets/ink.png",target)
        flow("pack",j,j/"bad",bad="返回素材")
        self.assertFalse((j/"bad").exists())

if __name__=="__main__":unittest.main(verbosity=2)
