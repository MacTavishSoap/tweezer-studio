"""Handle direction and brand clearance for registered, tip-left previews."""
from math import floor
from registered import MODELS

DEFAULT_CLEAR = 10
LEAD = {
    "straight": "Echo the straight taper with a slender pointed onset opening along the axis.",
    "dolphin": "Pick up the shallow sweep of the curved jaw at the shoulder and ease into the long handle.",
    "golden-feather": "Echo the bend with a small oblique turn at the narrow neck, opening into the broad belly.",
}

def limit(model, pct):
    """First protected x coordinate, rounded toward the tip for conservative fitting."""
    if type(pct) not in (int, float) or not 0 <= pct < 100:
        raise ValueError("tail_clear_pct 须为占整件全长的百分数，例如 10")
    left, _, right, _ = MODELS[model]["bounds"]
    stop = floor(right - (right-left)*pct/100)
    if stop <= min(x for x,y in MODELS[model]["window"]):
        raise ValueError("镊尾预留已占满试排区，请核对长度与模板")
    return stop

def check_boxes(model, pct, layers):
    stop = limit(model, pct)
    for layer in layers:
        x, _, width, _ = layer["box"]
        if x + width > stop + 1e-7:
            raise ValueError(f"LOGO_CLEAR · {model} / {layer['id']} 进入镊尾留底区，"
                             f"画框右界须 ≤ {stop} px。先移除尾端点缀或向前重排。")

def instruction(model, pct):
    left, _, right, _ = MODELS[model]["bounds"]
    start = min(x for x,y in MODELS[model]["window"])
    limit(model, pct)
    cue = (LEAD[model] + " Keep the metal point bare. Let the ground carry the eye to the "
           f"first printable shape at or after {100*(start-left)/(right-left):.1f}% of total length. "
           "Grow the same motif from narrow to full through the middle; avoid a square leading edge.")
    if pct:
        cue += (f" Finish all motifs before the final {pct:g}% of the total length. "
                "Carry only the uninterrupted ground through the rounded end. "
                "Leave it empty without a panel, placeholder, lettering or border.")
    return cue
