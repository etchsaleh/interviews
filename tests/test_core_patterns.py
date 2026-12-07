"""The 80/20 pattern map: every template works, every problem it points to exists."""
import pytest

from app import app
from core_patterns import PATTERN_BY_ID, PATTERNS, SPOT, TIERS
from problems import BY_ID


@pytest.mark.parametrize("pattern", PATTERNS, ids=[p["id"] for p in PATTERNS])
def test_template_passes_its_checks(pattern):
    namespace = {}
    exec(pattern["template"], namespace)
    exec(pattern["check"], namespace)


@pytest.mark.parametrize("pattern", PATTERNS, ids=[p["id"] for p in PATTERNS])
def test_pattern_points_at_real_problems(pattern):
    assert pattern["tier"] in TIERS
    assert pattern["transfer"], "a pattern needs at least one transfer problem"
    for pid in [pattern["anchor"], *pattern["transfer"]]:
        assert pid in BY_ID, pid
    assert len(pattern["solves"]) >= 5
    assert len(set(pattern["solves"])) == len(pattern["solves"])


def test_spot_items_are_well_formed():
    assert len({p["id"] for p in PATTERNS}) == len(PATTERNS)
    for item in SPOT:
        assert item["answer"] in PATTERN_BY_ID
        assert item["answer"] not in item["also"]
        assert all(a in PATTERN_BY_ID for a in item["also"])
    # every pattern can come up in the drill
    assert {item["answer"] for item in SPOT} == set(PATTERN_BY_ID)


def test_core_page_renders():
    html = app.test_client().get("/core").get_data(as_text=True)
    assert html.count('class="core-card"') == len(PATTERNS)
    assert 'id="core-data"' in html and "Spot the pattern" in html
