"""Offline tool gate. Installation is opt-in. Never invoke a generative provider."""
import argparse, json, os, platform, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from toolchain import find,versions
from studio import BASE,check,digest,read,save

TOOLS={"inkscape":("--version",r"Inkscape (\d+)\.(\d+)",(1,4)),
       "magick":("-version",r"ImageMagick (\d+)\.(\d+)",(7,0))}
URLS={"inkscape":"https://inkscape.org/release/","magick":"https://imagemagick.org/script/download.php"}
WIN={"inkscape":"Inkscape.Inkscape","magick":"ImageMagick.ImageMagick"}
CACHE=Path(".cache/tweezer/qualified.json")
LOCK=BASE/"baseline.json"

def installer(tool):
    name="inkscape" if tool=="inkscape" else "imagemagick"
    osname=platform.system()
    if osname=="Windows":
        return ["winget","install","--id",WIN[tool],"--exact","--source","winget"]
    if osname=="Darwin":
        return ["brew","install"]+(["--cask"] if tool=="inkscape" else [])+[name]
    if osname=="Linux" and shutil.which("apt-get"):
        return ["apt-get","install",name]
    return []

def inspect(tool):
    how=installer(tool)
    entry={"tool":tool,"installation":" ".join(how) or URLS[tool],"official":URLS[tool]}
    try:
        path=find(tool)
    except ValueError as e:
        return dict(entry,status="BAD_PATH" if os.getenv(tool.upper()+"_BIN") else "MISSING",error=str(e))
    flag,pattern,minimum=TOOLS[tool]
    try:
        text=subprocess.check_output([path,flag],timeout=20,stderr=subprocess.STDOUT).decode(errors="replace")
        m=re.search(pattern,text)
        ok=m and int(m[1])==minimum[0] and int(m[2])>=minimum[1]
        return dict(entry,status="OK" if ok else "VERSION_MISMATCH",path=path,version=text.splitlines()[0][:160])
    except (IndexError,OSError,subprocess.SubprocessError) as e:
        return dict(entry,status="BROKEN",path=path,error=str(e))

def doctor(install=False):
    checks=[inspect(name) for name in TOOLS]
    if install:
        for item in checks:
            if item["status"]!="MISSING":
                continue
            command=installer(item["tool"])
            if not command or not shutil.which(command[0]):
                continue
            if command[0]=="apt-get" and os.geteuid()!=0:
                continue
            print("安装缺失依赖",*command,flush=True)
            result=subprocess.run(command)
            if result.returncode:
                print("安装未完成",result.returncode,file=sys.stderr)
        checks=[inspect(name) for name in TOOLS]
    if sys.version_info<(3,10) or any(x["status"]!="OK" for x in checks):
        print(json.dumps(dict(state="BLOCKED_TOOL",python=sys.version.split()[0],checks=checks,
            resume="python scripts/preflight.py qualify",generation_calls=0),ensure_ascii=False,indent=2))
        raise ValueError("先修复依赖，刷新 PATH 后复检。禁止改用脚本画图或调用生图。")
    return checks

def signature():
    baseline=read(LOCK)
    for name,sha in baseline["assets"].items():
        check(digest(BASE/name)==sha,"基准资源变动 "+name+"，请从原版本恢复或另设基线")
    return dict(toolchain=versions(),bins={k:digest(Path(find(k))) for k in TOOLS},
        baseline=digest(LOCK),scripts={p.name:digest(p) for p in sorted(Path(__file__).parent.glob("*.py"))})

def qualify():
    from collection import assemble
    doctor()
    if CACHE.exists():
        CACHE.unlink()
    stamp=signature()
    with tempfile.TemporaryDirectory() as temp:
        output=Path(temp)/"replay"
        assemble(output,[])
        result=subprocess.run([find("magick"),"compare","-metric","AE",str(output/"detail.png"),
            str(BASE/"three-models.png"),"null:"],capture_output=True,timeout=60)
        check(result.returncode in (0,1),"像素比较失败")
        diff=int(float(result.stderr.decode().split()[0]))
        if diff or result.returncode:
            CACHE.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(output/"detail.png",CACHE.with_name("drift.png"))
            raise ValueError(f"RENDER_DRIFT · 差异像素 {diff}，参考环境见 assets/baseline.json，对照 .cache/tweezer/drift.png。勿覆盖基准")
    save(CACHE,dict(state="QUALIFIED",changed_pixels=diff,stamp=stamp,generation_calls=0))
    print("QUALIFIED · 三款 Inkscape 离线复演，差异像素 0，生图请求 0。只验证软件和套版。")

def require():
    doctor()
    check(CACHE.is_file(),"NEED_REPLAY · 从同一项目根运行 preflight.py qualify")
    data=read(CACHE)
    check(data.get("state")=="QUALIFIED" and data.get("changed_pixels")==0 and data.get("stamp")==signature(),
          "NEED_REPLAY · 工具、程序或基准有变化，重跑 preflight.py qualify")
    return data

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["doctor","install-missing","qualify","status"])
    a=p.parse_args()
    if a.action=="qualify":
        qualify()
    elif a.action=="status":
        print(require()["state"])
    else:
        print(json.dumps(dict(state="TOOLS_FOUND",checks=doctor(a.action=="install-missing"),
            next="qualify",generation_calls=0),ensure_ascii=False,indent=2))

if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,IndexError,KeyError,subprocess.SubprocessError) as err:
        sys.exit("BLOCKED · "+str(err))
