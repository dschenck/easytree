"""
Run the examples (:code:`>>>`) of the README and of the documentation, so that they cannot
become wrong.

Each page is run as a single doctest, in order: an example can use the names defined by the
previous ones on the same page. The outputs in the documentation are pretty-printed for
readability, so an output is accepted if it is the same as the actual output once the
whitespace is normalized, or if both are the same Python value (e.g. :code:`{"a": 1}` and
:code:`{'a': 1}`).

The page which compares easytree to other libraries is not run: it shows the behaviour of
libraries which are not dependencies, and which may change.
"""

import ast
import doctest
import json
import pathlib
import re

import pytest

import easytree

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXCLUDED = {"docs/contents/comparison.rst"}


def _pages():
    paths = [ROOT / "README.md", ROOT / "docs" / "index.rst"]
    paths += sorted((ROOT / "docs" / "contents").glob("*.rst"))
    pages = []
    for path in paths:
        page = path.relative_to(ROOT).as_posix()
        if page not in EXCLUDED and path.exists() and ">>>" in path.read_text("utf-8"):
            pages.append(page)
    return pages


def _normalize(text):
    text = text.strip()
    try:
        return "value", json.dumps(ast.literal_eval(text), default=str)
    except (ValueError, SyntaxError):
        return "text", re.sub(r"\s+", " ", text)


class Checker(doctest.OutputChecker):
    def check_output(self, want, got, optionflags):
        # in markdown, the expected output of the last example runs up to the closing fence
        want = want.split("```")[0]
        if super().check_output(want, got, optionflags):
            return True
        return _normalize(want) == _normalize(got)


@pytest.mark.parametrize("page", _pages())
def test_examples(page):
    path = ROOT / page
    test = doctest.DocTestParser().get_doctest(
        path.read_text("utf-8"), {"easytree": easytree}, page, str(path), 0
    )
    runner = doctest.DocTestRunner(
        checker=Checker(),
        optionflags=doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE,
    )
    report = []
    runner.run(test, out=report.append, clear_globs=True)
    assert runner.failures == 0, "".join(report)
