"""Topic filter: every topic resolves to real patterns, and every problem is filed somewhere."""
from app import app
from core_patterns import PATTERN_BY_ID, PATTERNS
from problems import ALL_PROBLEMS, BY_ID
import topics

# Problems that don't practise an algorithm or a practical technique from the list.
UNFILED = {"ai-agent-loop", "ai-rag-retrieval", "debugger-tutorial"}


def test_topics_point_at_real_patterns_and_problems():
    assert len({t["id"] for t in topics.TOPICS}) == len(topics.TOPICS)
    homes = [pid for t in topics.TOPICS for pid in t["patterns"]]
    assert sorted(homes) == sorted(PATTERN_BY_ID), "each pattern lives in exactly one topic"
    for t in topics.TOPICS:
        assert t["group"] in ("Algorithms", "Practical")
        for _, pid in t["guide"]:
            assert pid in PATTERN_BY_ID
        assert all(tag == tag.lower() for tag in t["tags"])
    for table in (topics.ADD, topics.REMOVE):
        for tid, ids in table.items():
            assert tid in topics.BY_ID
            assert all(pid in BY_ID for pid in ids)


def test_every_problem_has_a_topic():
    missing = {p["id"] for p in ALL_PROBLEMS if not topics.problem_topics(p)}
    assert missing == UNFILED


def test_pattern_problems_sit_in_their_patterns_topic():
    for p in PATTERNS:
        home = topics.PATTERN_TOPIC[p["id"]]
        for pid in [p["anchor"], *p["transfer"]]:
            if pid not in topics.REMOVE.get(home, ()):
                assert home in topics.problem_topics(BY_ID[pid]), (p["id"], pid)


def test_every_pattern_has_intuition_and_steps():
    for p in PATTERNS:
        assert len(p["intuition"]) > 150 and len(p["recipe"]) >= 3, p["id"]


def test_problem_list_has_the_topic_filter():
    html = app.test_client().get("/").get_data(as_text=True)
    assert 'id="topic-filter"' in html
    assert html.count('class="topic-panel"') == len(topics.TOPICS)
    assert html.count("data-topics=") == len(ALL_PROBLEMS)
    assert 'data-id="number-of-islands"' in html and 'href="/core#core-graph-dfs"' in html


def test_core_page_shows_intuition_and_topic_guide():
    html = app.test_client().get("/core").get_data(as_text=True)
    assert html.count('class="core-intuition"') == len(PATTERNS)
    assert html.count('class="core-recipe"') == len(PATTERNS)
    assert 'id="by-topic"' in html
