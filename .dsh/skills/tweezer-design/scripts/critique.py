"""Offline checks for v0.6. Visual observations come from the reviewer."""
import hashlib
import json
import re
import unicodedata
from datetime import datetime, timezone

from art import clean, insist, normalize, words

import unity

VERSION = unity.VERSION
GUARDED = ("0.6.0", *unity.UNIFIED)
MODES = ("scene", "motif", "repeat", "palette", "material", "hybrid")


def blank():
    return dict(mode="", visual_title="", unit="", variations=[], join_rule="",
                misread="", risk_cues=[])


def canonical(s):
    return normalize(unicodedata.normalize("NFKC", s))


def strings(value, name, minimum):
    insist(isinstance(value, list) and all(isinstance(s, str) and s.strip() for s in value)
           and len({canonical(s) for s in value}) >= minimum, f"{name} 至少 {minimum} 个不同的非空项")


def validate(b):
    t = b.get("translation")
    insist(isinstance(t, dict), "缺少 translation，按新版 new 生成的结构补齐转译卡")
    words(t, ("mode", "visual_title", "unit", "join_rule", "misread"))
    insist(t["mode"] in MODES, "translation.mode 请选择 " + " / ".join(MODES))
    strings(t["risk_cues"], "risk_cues", 2)
    strings(t["variations"], "variations", 2 if t["mode"] in ("repeat", "hybrid") else 1)
    if t["mode"] != "scene":
        insist(normalize(t["visual_title"]) != normalize(b["theme"]),
               "转译稿需给出不照搬题名的 visual_title")
    clean("\n".join([t["visual_title"], t["unit"], *t["variations"], t["join_rule"]]))


def direction(b):
    """Only visible instructions belong in the concept. Never leak the feared object."""
    validate(b)
    t = b["translation"]
    return "\n".join([t["visual_title"], t["unit"], *t["variations"], t["join_rule"]])


def hits(prompt, cues):
    # Ignore the compiler's negative section. No global style dictionary.
    positive = re.sub(r"(?ms)^AVOID\s*\n.*?(?=^(?:OUTPUT|WHOLE OBJECT)$|\Z)", "", prompt)
    positive = canonical(positive)
    found = []
    for cue in cues:
        term = canonical(cue)
        expr = re.escape(term)
        if term.isascii():
            expr = r"(?<![a-z0-9])" + expr + r"(?![a-z0-9])"
        if re.search(expr, positive):
            found.append(cue)
    return found


def forecast(b, concept, layers, key):
    name = concept["variant"]
    t = b["translation"]
    prompts = [("concept", concept["prompt"])]
    prompts.extend((l["id"], l["prompt"]) for l in layers if l["variant"] == name)
    scans = [dict(id=i, sha256=hashlib.sha256(s.encode()).hexdigest(), matches=hits(s, t["risk_cues"]))
             for i, s in prompts]
    details = {"unity": unity.forecast(b, name)} if "unity" in b else {}
    return dict(key=key, variant=name, possible_misread=t["misread"], scans=scans, **details,
                warnings=[row["id"] for row in scans if len(row["matches"]) >= 2])


def precheck(report, expected):
    insist(report.get("inspection") == expected, "预审与当前概念或分层指令不符，检查版本")
    insist(report.get("decision") == "clear", "尚未通过造型预审，先检查 precheck 下的对应方案")
    words(report, ("reviewer", "reads_as", "evidence"))
    insist(not hits(report["reads_as"], [expected["possible_misread"]]),
           "仍有主体误读，修改造型后重新 plan")
    if "unity" in expected:
        fields = ("alternative", "contact")
        if "small_read" in expected["unity"]["structure"]:
            fields += ("at_risk",)
        unity.distinct(report.get("challenge"), fields, "precheck.challenge")
    if expected["warnings"]:
        words(report, ("why_safe",))
        insist(normalize(report["why_safe"]) != normalize(report["evidence"]),
               "说明共现线索为何不会合成误读，不能重复观察")


def axis_reference(model, variant):
    """Fractions of the original template, never of the generated image margins."""
    left, _, right, _ = model["bounds"]

    def span(lo, hi):
        return [round(100 * (x - left) / (right - left), 1) for x in (lo, hi)]

    xs = [p[0] for p in model["window"]]
    return dict(model=model["id"], axis="tip 0% to rounded end 100%",
                window_pct=span(min(xs), max(xs)),
                boxes_pct={l["id"]: span(l["box"][0], l["box"][0] + l["box"][2])
                           for l in variant["layers"]})


def perception(final=False):
    result = dict(reads_as="", match="pending", appeal="pending",
                  reason_to_choose="", substitute="")
    if not final:
        result.update(template="pending", template_evidence="")
    return result


def blockers(p, final=False, misread=None):
    insist(isinstance(p, dict), "请补填 perception 视觉判断")
    words(p, ("reads_as", "reason_to_choose", "substitute"))
    insist(p.get("match") in ("aligned", "misread", "unclear"), "请判断第一眼的主体或关系 match")
    insist(p.get("appeal") in ("candidate", "weak", "uncertain"), "请填写吸引力假设 appeal")
    issues = []
    if p["match"] != "aligned" or (misread and hits(p["reads_as"], [misread])):
        issues.append("主体误读或辨识不清")
    if p["appeal"] != "candidate":
        issues.append("选购理由不足或仍不确定")
    if not final:
        words(p, ("template_evidence",))
        insist(p.get("template") in ("plausible", "reflow", "infeasible"), "请核对模板差异 template")
        if p["template"] == "infeasible":
            issues.append("无法适配模板")
    return issues


def feedback_path(folder, name):
    return folder / (name + ".feedback.jsonl")


def feedback(folder, task, rec):
    path = feedback_path(folder, task["id"])
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        insist(row["variant"] == task["id"] and row["asset_sha256"] == rec["asset_sha256"]
               and row["prompt_sha256"] == task["prompt_sha256"], "反馈与本次图像或指令不符")
        insist(row["decision"] in ("keep", "revise", "reject"), "反馈结论无效")
        words(row, ("evidence",))
        rows.append(row)
    return rows


def note(folder, task, rec, decision, evidence):
    insist(evidence.strip() and decision in ("keep", "revise", "reject"), "请记录实际用户反馈")
    feedback(folder, task, rec)
    row = dict(variant=task["id"], asset_sha256=rec["asset_sha256"], prompt_sha256=task["prompt_sha256"],
               source="user", decision=decision, evidence=evidence.strip(),
               recorded_at=datetime.now(timezone.utc).isoformat())
    with feedback_path(folder, task["id"]).open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def verdict(result, form, history, misread, require_unity=False, scale=True):
    issues = blockers(form.get("perception"), misread=misread)
    if require_unity:
        issues.extend(unity.blockers(form.get("unity"),scale))
    if form["scores"]["identity"] <= 1 or form["scores"]["appeal"] <= 1:
        issues.append("主题辨识或商品吸引力被评为缺失或极弱")
    user = history[-1]["decision"] if history else "unknown"
    if user in ("revise", "reject"):
        issues.append("用户要求退修或淘汰")
    decision = result["decision"]
    if user == "reject":
        decision = "reject"
    elif issues and decision == "accept":
        decision = "revise"
    return dict(result, decision=decision, reviewer_decision=result["decision"],
                user_decision=user, blockers=issues, template=form["perception"]["template"],
                feedback_count=len(history),
                feedback_sha256=hashlib.sha256(json.dumps(history, sort_keys=True).encode()).hexdigest())
