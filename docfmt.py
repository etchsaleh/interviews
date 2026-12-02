"""Show the reference's doctest examples as scannable tables (What · Code · Result).

PYTHON_REFERENCE.md keeps its examples in doctest form (`>>> code` then the output) so
tools/check_reference.py can run every one. That form is hard to scan, so at render time each
block becomes a table: one row per idea, with the comment as the label, the code without
prompts, and the value it produces. Statements that only set something up are grouped with
the expression that shows their result.
"""
import doctest
import html
import io
import re
import tokenize

FENCE = re.compile(r"^```python\n(.*?)^```\s*$", re.S | re.M)
INLINE_CODE = re.compile(r"`([^`]+)`")
MAX_ROW_LINES = 7
_parser = doctest.DocTestParser()


def _split_comment(source):
    """(code, label): the comment on the example's first line is its label; comments further
    down (inside a function body, say) explain the code and stay in it. The tokenizer finds the
    comment, so '#' or apostrophes inside strings are left alone."""
    lines = source.rstrip("\n").splitlines()
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            if tok.type == tokenize.COMMENT and tok.start[0] == 1:
                lines[0] = lines[0][:tok.start[1]].rstrip()
                return "\n".join(lines), tok.string.lstrip("#").strip()
            if tok.start[0] > 1:
                break
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return "\n".join(lines), ""


def _is_import(code):
    return all(re.match(r"(from\s+\S+\s+)?import\s", line) for line in code)


def _rows(examples):
    rows, code, pending = [], [], []
    for ex in examples:
        text, note = _split_comment(ex.source)
        too_long = len(code) + text.count("\n") + 1 > MAX_ROW_LINES
        # a new idea starts when the pending setup is long or this line has its own label,
        # but a lone import stays with the code that uses it
        if code and not _is_import(code) and (too_long or (note and pending)):
            rows.append(("\n".join(code), "", "; ".join(pending)))
            code, pending = [], []
        if note:
            if code and _is_import(code):
                pending = []  # the code's own label describes the row better than its import's
            pending.append(note)
        code.append(text)
        if ex.want:
            rows.append(("\n".join(code), ex.want.rstrip("\n"), "; ".join(pending)))
            code, pending = [], []
    if code:
        rows.append(("\n".join(code), "", "; ".join(pending)))
    return rows


def _note_html(note):
    escaped = html.escape(note)
    return INLINE_CODE.sub(lambda m: f"<code>{m.group(1)}</code>", escaped)


def _table(rows):
    out = ['<div class="ex-table" role="table">',
           '<div class="ex-head" role="row"><span role="columnheader">What</span>'
           '<span role="columnheader">Code</span><span role="columnheader">Result</span></div>']
    for code, result, note in rows:
        result_cell = (f'<pre><code class="language-python">{html.escape(result)}</code></pre>' if result
                       else '<span class="ex-none">no output</span>')
        out.append(
            '<div class="ex-row" role="row">'
            f'<div class="ex-what" role="cell">{_note_html(note)}</div>'
            f'<div class="ex-code" role="cell"><pre><code class="language-python">{html.escape(code)}</code></pre></div>'
            f'<div class="ex-result" role="cell">{result_cell}</div>'
            '</div>')
    out.append("</div>")
    return "\n".join(out)


def example_tables(markdown_text):
    """Replace doctest code blocks with example tables; other code blocks stay as they are."""
    def replace(m):
        body = m.group(1)
        if ">>>" not in body:
            return m.group(0)
        examples = _parser.get_examples(body)
        covered = sum(len(e.source.splitlines()) + len(e.want.splitlines()) for e in examples)
        if not examples or covered != len([line for line in body.splitlines() if line.strip()]):
            return m.group(0)  # prose mixed into the block: leave it alone
        return "\n" + _table(_rows(examples)) + "\n"
    return FENCE.sub(replace, markdown_text)
