import doctest
import re
from pathlib import Path

from docfmt import _rows, example_tables

ROOT = Path(__file__).resolve().parent.parent
BLOCK = """```python
>>> point = (3, 4)
>>> x, y = point               # unpacking
>>> x, y
(3, 4)
>>> (1,)                       # one-element tuple
(1,)
>>> def f(xs):
...     return min(xs), max(xs)
>>> f([4, 1])
(1, 4)
```"""


def test_rows_group_setup_with_the_line_that_shows_the_result():
    rows = _rows(doctest.DocTestParser().get_examples(BLOCK.split("\n", 1)[1].rsplit("```", 1)[0]))
    assert rows[0] == ("point = (3, 4)\nx, y = point\nx, y", "(3, 4)", "unpacking")
    assert rows[1] == ("(1,)", "(1,)", "one-element tuple")
    assert rows[2][0].startswith("def f(xs):\n    return") and rows[2][1] == "(1, 4)"


def test_doctest_blocks_become_tables_and_other_blocks_stay():
    plain = "```python\nprint('hi')\n```"
    html = example_tables(BLOCK + "\n\n" + plain)
    assert html.count('class="ex-row"') == 3 and ">>>" not in html.split("```python")[0]
    assert "```python\nprint('hi')\n```" in html  # untouched


def test_code_is_escaped_and_backticks_in_labels_become_code():
    html = example_tables("```python\n>>> '<b>'  # the `repr` of a tag\n'<b>'\n```")
    assert "&lt;b&gt;" in html and "<code>repr</code>" in html


def test_every_reference_example_survives_the_conversion():
    md = (ROOT / "PYTHON_REFERENCE.md").read_text()
    html = example_tables(md)
    parser = doctest.DocTestParser()
    blocks = [b for b in re.findall(r"```python\n(.*?)```", md, re.S) if ">>>" in b]
    examples = sum(len(parser.get_examples(b)) for b in blocks)
    assert examples > 300 and html.count('class="ex-table"') == len(blocks)
    assert "&gt;&gt;&gt;" not in html  # no prompts left in the rendered page


def test_every_reference_example_row_has_a_label():
    md = (ROOT / "PYTHON_REFERENCE.md").read_text()
    parser = doctest.DocTestParser()
    blocks = [b for b in re.findall(r"```python\n(.*?)```", md, re.S) if ">>>" in b]
    unlabeled = [code for b in blocks for code, _, note in _rows(parser.get_examples(b)) if not note]
    assert not unlabeled, unlabeled[:3]


def test_only_the_first_line_comment_is_the_label():
    rows = _rows(doctest.DocTestParser().get_examples(
        ">>> def f(s):  # count letters\n...     return len(s)  # it's simple\n>>> f('a#b')\n3\n"))
    assert rows == [("def f(s):\n    return len(s)  # it's simple\nf('a#b')", "3", "count letters")]
