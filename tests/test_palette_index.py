from copy import deepcopy
from pathlib import Path
import json

import pytest

from pattern_rights.palette_index import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]

from catalog_fixtures import through


# TRAP-50

def test_fusion_stable_when_text_scale_changes():
    sample = scenario()
    from pattern_rights.palette_index.postings import fused
    a=[{"id":"w","text_hit":2,"palette_hit":1},{"id":"x","text_hit":1,"palette_hit":4}]
    assert fused(a)==fused([row | {"text_hit":1000*row["text_hit"]} for row in a])


def test_ink_gray_is_achromatic():
    sample = scenario()
    from pattern_rights.palette_index.postings import hue_class
    assert hue_class([134,135,134])==8


def test_vendor_synonym_expands_text_terms():
    sample = scenario()
    sample["query"]="谷物纹"
    assert "麦穗" in through(sample, "palette_index")["expanded_terms"] and through(sample, "palette_index")["candidates"]


def test_matching_hue_does_not_override_unrelated_query():
    sample = scenario()
    sample["query"]="检验员冲压证"
    assert through(sample, "palette_index")["candidates"]==[]
