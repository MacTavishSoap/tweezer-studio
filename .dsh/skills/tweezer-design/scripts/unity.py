"""Shared drawing constraints, per-layout intent and independent visual checks."""
import re

VERSION = "0.8.0"
UNIFIED = ("0.7.0", VERSION)
SCALE = ("small_read", "quiet")
SHARED = ("values", "light", "edges", "marks")
LAYOUT = ("carrier", "interaction", "without_focus", "omit")
JUDGMENTS = {
    "composition": ("integrated", "decal", "构图像孤立贴标"),
    "value": ("coherent", "jump", "亮暗关系脱节"),
    "hand": ("consistent", "mixed", "边缘、光向或笔触不统一"),
    "necessity": ("earned", "filler", "出现无依据的装饰套用"),
}


def blank(fields):
    return dict.fromkeys(fields, "")


def distinct(data, fields, location):
    if not isinstance(data, dict):
        raise ValueError("缺少 "+location)
    seen = set()
    for key in fields:
        val = data.get(key)
        if not isinstance(val, str) or not val.strip():
            raise ValueError("需要填写 "+location+"."+key)
        normalized = "".join(val.casefold().split())
        if normalized in seen:
            raise ValueError(location+" 各项不能重复同一句话")
        seen.add(normalized)


def validate(b, scale=True):
    distinct(b.get("unity"), SHARED, "unity")
    tail = b["surface"].get("tail")
    if tail is not None and (not isinstance(tail, str) or not re.fullmatch("#[a-fA-F0-9]{6}", tail)):
        raise ValueError("渐变尾色 surface.tail 应为 #RRGGBB，纯底省略或 null")
    if "tail_clear_pct" not in b:
        raise ValueError("请保留 tail_clear_pct 并确认尾标净空")
    structures = set()
    shared_text=shared(b).casefold()
    for v in b["variants"]:
        intent = v.get("structure")
        distinct(intent, LAYOUT + (SCALE if scale else ()), v["id"]+".structure")
        structures.add("".join(intent["carrier"].casefold().split()))
        for layer in v["layers"]:
            for term in layer.get("exclusive", []):
                if term.casefold() in shared_text:
                    raise ValueError("共享画法含图层专属词 "+term+"，移入 binding")
            if not layer.get("locked_sha256"):
                distinct(layer, ("binding",), v["id"]+"."+layer["id"])
    if len(structures) < 2:
        raise ValueError("三个方案至少比较两种不同的构图关系，不能只移动同一组素材")


def shared(b):
    """Only medium and colour relationships cross into isolated asset requests."""
    s = b["surface"]
    base = s["color"]
    if s.get("tail") and s["tail"].upper() != base.upper():
        base += " at the tip to " + s["tail"] + " at the tail"
    return "\n".join(["SHARED PRINT LANGUAGE", "Ground colour reference: "+base,
                      *[b["unity"][k] for k in SHARED]])


def review_form(scale=True):
    form = dict.fromkeys(JUDGMENTS, "pending") | blank(("remains", "bright_edge", "mark_match", "deletion"))
    if scale:
        form.update(hierarchy="pending", small_view="", competition="")
    return form


def blockers(observed, scale=True):
    fields = ("remains", "bright_edge", "mark_match", "deletion")
    distinct(observed, fields + (("small_view", "competition") if scale else ()), "review.unity")
    result = []
    for name, (good, bad, reason) in JUDGMENTS.items():
        verdict = observed.get(name)
        if verdict not in (good, bad, "uncertain"):
            raise ValueError("请实看后填写 review.unity."+name)
        if verdict != good:
            result.append(reason if verdict == bad else "未确认整体关系 "+name)
    if scale:
        status = observed.get("hierarchy")
        issues = {"lost":"缩图后关键形状或节奏消失", "competing":"次要细节争抢视线",
                  "uncertain":"未确认缩图层次"}
        if status in issues:
            result.append(issues[status])
        elif status != "clear":
            raise ValueError("请实看缩图后填写 review.unity.hierarchy")
    return result


def forecast(b, name):
    v = next(v for v in b["variants"] if v["id"] == name)
    return dict(shared=b["unity"], structure=v["structure"],
                locked=[l["id"] for l in v["layers"] if l.get("locked_sha256")])
