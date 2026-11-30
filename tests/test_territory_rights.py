from copy import deepcopy
from pathlib import Path
import json

import pytest

from pattern_rights.territory_rights import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]

from catalog_fixtures import through


def test_different_scope_must_be_cleared_per_region_and_channel():
    sample = scenario()
    sample["brief"]["regions"].append("FR")
    assert any(["FR","门店"] in row.get("uncovered",[]) for row in through(sample, "territory_rights")["rejects"])


def test_expiry_exact_end_date_covers_half_open_usage():
    sample = scenario()
    result=through(sample, "territory_rights")
    assert any(row["id"]=="W-17" for row in result["licensed"])


def test_relicensed_prior_revision_does_not_cover_new_pattern():
    sample = scenario()
    sample["licenses"][0]["revision"]=1
    assert any(row["id"]=="W-17" and row["status"]=="LICENSE_GAP" for row in through(sample, "territory_rights")["rejects"])


def test_meter_price_is_checked_before_color_scoring():
    sample = scenario()
    sample["brief"]["budget"]=12
    assert all(row["upper_price"]<=12 for row in through(sample, "territory_rights")["licensed"])


def test_malformed_vendor_license_is_quarantined():
    sample=scenario()
    sample["licenses"].append({"key":"裂页授权"})
    result=through(sample,"license_shortlist")
    assert len(result["results"])==2
    assert any(row.get("status")=="BAD_LICENSE" for row in result["rejects"])


def test_decimal_fee_uses_invoice_cents_at_budget_boundary():
    sample=scenario()
    sample["brief"]["budget"]=12.3
    sample["patterns"][0]["price"]=12.2
    sample["licenses"][0]["royalties"]=.1
    result=through(sample,"territory_rights")
    assert next(row for row in result["licensed"] if row["id"]=="W-17")["upper_price"]==12.30
