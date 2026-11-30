from copy import deepcopy
from pathlib import Path
import json

import pytest

from pattern_rights.motif_brief import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]

from catalog_fixtures import through


def test_parse_swatch_retains_channels():
    sample = scenario()
    assert through(sample, "motif_brief")["palette"][0]==[200,173,117]


def test_invalid_paint_color_fails():
    sample = scenario()
    sample["brief"]["swatches"]=["#23Z678"]
    with pytest.raises(ValueError,match="十六位|六位"):
        through(sample, "motif_brief")


def test_cannot_submit_reversed_print_period():
    sample = scenario()
    sample["brief"]["print_until"]=sample["brief"]["print_from"]
    with pytest.raises(ValueError,match="区间"):
        through(sample, "motif_brief")


def test_market_tags_are_unique():
    sample = scenario()
    sample["brief"]["regions"] *= 2
    assert through(sample, "motif_brief")["regions"]==["CN-EAST"]
