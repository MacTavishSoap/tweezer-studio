#!/usr/bin/env python3
"""Compose the three registered templates using Inkscape. This never produces a manufacturing file."""
import argparse, base64, json, shutil, tempfile, sys, subprocess
from pathlib import Path
from xml.etree import ElementTree as ET
from registered import sheet, MODELS, INDEX, box_in_window, fit_pixel_art, INK, LINK
from studio import BASE, inkbin, check, compare_clip, write_svg, tag, save, run, read, digest

def assemble(out,reports):
    check(not out.exists(),"请使用新目录")
    exe=inkbin()
    root=sheet(list(MODELS))
    records=[]
    if reports:
        check(len(reports)==3,"请依次给出三份 proof 的 report.json")
        for model,r in zip(MODELS,reports):
            data=read(r)
            check(data["model"]==model and data["status"]=="REVIEW_ONLY" and data["units"]=="px" and data.get("source_sha256")==INDEX["sha256"], "请使用相同底图、顺序正确且无裁切的三份报告")
            svg=r.with_name("REVIEW.svg")
            check(digest(svg)==data["svg_sha256"],"方案已在外部改动，请先复核并单独排版")
            source=ET.parse(svg).getroot()
            for index,l in enumerate(data["layers"]):
                g=source.find(f"./{tag('g')}[@id='{l['id']}']")
                check(g is not None,"缺少置入层")
                g.set("id",model+"-"+str(index))
                g.set(INK+"label",MODELS[model]["name"]+" · "+g.get(INK+"label",""))
                g.set("clip-path",f"url(#zone-{model})")
                for child in g:
                    child.set("id",g.get("id")+"-art")
                root.append(g)
                records.append(dict(model=model,layer=g.get("id"),source=l["sha256"]))
    else:
        for l in read(BASE/"templates/placements.json"):
            model=l["model"]
            check(box_in_window(l["box"],MODELS[model]["window"]),f"试排越界 {model}")
            p=BASE/l["file"]
            g=ET.SubElement(root,tag("g"),{"id":model,INK+"groupmode":"layer",INK+"label":MODELS[model]["name"]+" · "+l["motif"],"clip-path":f"url(#zone-{model})"})
            attrs=fit_pixel_art(p,l["box"],l["turn"])
            attrs[LINK]="data:image/png;base64,"+base64.b64encode(p.read_bytes()).decode()
            ET.SubElement(g,tag("image"),attrs)
            records.append(dict(**l,layer=model,source=digest(p)))
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        td=Path(tmp)
        for item in records:
            item["mask_diff"]=compare_clip(exe,root,item["layer"],td,96)
            check(item["mask_diff"] and item["mask_diff"]["alpha_over_1pct"]==0,"套版可能有可见裁切，请先复核 "+item["model"])
        write_svg(td/"collection.svg",root)
        run([exe,td/"collection.svg","--export-area-page","--export-dpi=96","--export-filename="+str(td/"collection.png")])
        run([exe,td/"collection.svg","--export-area=34:320:1050:782","--export-width=2032","--export-filename="+str(td/"detail.png")])
        info=run([exe,td/"collection.svg","--query-all"])
        check(all(l["layer"]+"," in info for l in records),"复开后缺层")
        out.mkdir()
        for f in ["collection.svg","collection.png","detail.png"]:
            shutil.copyfile(td/f,out/f)
    save(out/"report.json",dict(source_sha256=INDEX["sha256"],units="px",production_ready=False,
         sample=not bool(reports),inkscape=run([exe,"--version"]),placements=records))
    print(out)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("reports",type=Path,nargs="*")
    a=p.parse_args()
    try:
        assemble(a.out.resolve(),a.reports)
    except (ValueError,KeyError,OSError,subprocess.SubprocessError,ET.ParseError) as e:
        sys.exit("检查未通过 · "+str(e))
