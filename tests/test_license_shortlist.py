from copy import deepcopy
from pathlib import Path
import json

import pytest

from pattern_rights.license_shortlist import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]

from catalog_fixtures import through


def test_multiple_original_designs_remain_after_deduplication():
    sample = scenario()
    result=through(sample, "license_shortlist")
    assert len(result["results"])>=2
    assert len({x["family"] for x in result["results"]})==len(result["results"])


def test_unknown_regions_return_authorization_gap():
    sample = scenario()
    sample=scenario("empty")
    assert through(sample, "license_shortlist")["results"]==[] and through(sample, "license_shortlist")["summary"]["status"]=="REQUEST_NEW_DESIGN"


# TRAP-53

def test_unrelated_order_does_not_change_pattern_ranks():
    sample = scenario()
    before=through(sample, "license_shortlist")
    through(scenario("edge"),"license_shortlist")
    assert through(sample, "license_shortlist")==before


def test_duplicate_family_is_in_rejection_ledger():
    sample = scenario()
    result=through(sample, "license_shortlist")
    assert any(row.get("status")=="DUPLICATE_DESIGN_FAMILY" for row in result["rejects"])
