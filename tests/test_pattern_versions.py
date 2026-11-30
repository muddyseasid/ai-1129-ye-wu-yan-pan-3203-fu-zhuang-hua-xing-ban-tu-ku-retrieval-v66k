from copy import deepcopy
from pathlib import Path
import json

import pytest

from pattern_rights.pattern_versions import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]

from catalog_fixtures import through


# TRAP-42

def test_pending_swatch_revision_not_ranked():
    sample = scenario()
    result=through(sample, "pattern_versions")
    assert [row["revision"] for row in result["current"] if row["id"]=="W-17"]==[2]


# TRAP-25

def test_colour_library_conflict_is_explicit():
    sample = scenario()
    sample["patterns"].append(sample["patterns"][0] | {"price":999})
    assert any(row["status"]=="REVISION_CONFLICT" for row in through(sample, "pattern_versions")["rejects"])


def test_withdrawn_pattern_does_not_revive():
    sample = scenario()
    sample["patterns"][0]["retired"]=True
    assert all(row["id"]!="W-17" for row in through(sample, "pattern_versions")["current"])


def test_duplicate_identical_edition_does_not_duplicate_asset():
    sample = scenario()
    before=through(sample, "pattern_versions")["current"]
    sample["patterns"].append(sample["patterns"][0])
    assert through(sample, "pattern_versions")["current"]==before
