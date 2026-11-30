from copy import deepcopy
from pathlib import Path
import json

import pytest

from pattern_rights.swatch_distance import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]

from catalog_fixtures import through


# TRAP-52

def test_reversing_order_of_swatch_ids_preserves_colour_distance():
    sample = scenario()
    from pattern_rights.swatch_distance.color_difference import pair
    ref=sample["brief"]["swatches"]
    a=[[190,175,120],[20,101,155]]
    b=[[189,176,121],[21,101,158],[100,30,30]]
    assert pair(a,b)==pair(a,list(reversed(b)))


# TRAP-43

def test_empty_palette_returns_undefined_distance_not_nan():
    sample = scenario()
    sample["brief"]["swatches"]=[]
    assert through(sample, "swatch_distance")["matches"] and all(row["mean_delta_e"] is None for row in through(sample, "swatch_distance")["matches"])


def test_lab_white_near_reference():
    sample = scenario()
    from pattern_rights.swatch_distance.color_difference import lab
    light,a,b=lab([255,255,255])
    assert light==pytest.approx(100,abs=1e-3) and abs(a)+abs(b)<1e-3


def test_mean_cannot_hide_one_unusable_colour():
    sample = scenario()
    sample["patterns"][0]["swatches"][-1]="#FFFFFF"
    assert any(row["id"]=="W-17" and row["status"]=="PALETTE_MISMATCH" for row in through(sample, "swatch_distance")["rejects"])
