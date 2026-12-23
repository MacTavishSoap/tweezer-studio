"""Locate the same two CLI programs for preflight, measurement and export."""
import os, shutil, sys, platform, subprocess
from pathlib import Path

def find(tool):
    override=os.environ.get(tool.upper()+"_BIN")
    names=[override] if override else (["inkscape.com","inkscape"] if tool=="inkscape" else ["magick"])
    for name in names:
        path=shutil.which(name)
        if path:
            return path
    if not override and tool=="inkscape":
        paths=[Path(os.environ.get("ProgramFiles",r"C:\Program Files"))/"Inkscape/bin/inkscape.com"] if os.name=="nt" else [Path("/Applications/Inkscape.app/Contents/MacOS/inkscape")]
        for path in paths:
            if path.is_file():
                return str(path)
    raise ValueError(f"未发现 {tool}，检查 PATH 或 {tool.upper()}_BIN 指向的可执行文件")

def versions():
    result={"os":platform.system(),"python":platform.python_version()}
    for name,flag in [("inkscape","--version"),("magick","-version")]:
        path=find(name)
        line=subprocess.check_output([path,flag],timeout=20).decode(errors="replace").splitlines()[0]
        if name=="magick" and "ImageMagick 7." not in line:
            raise ValueError("需要 ImageMagick 7 的 magick")
        result[name]=line.partition(" https://")[0]
    if sys.version_info<(3,10):
        raise ValueError("需要 Python 3.10 或更高版本")
    return result
