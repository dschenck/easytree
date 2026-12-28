Contributing
============

Contributions are welcome: bug reports, fixes, documentation and tests. For anything that adds or changes functionality, please open an issue first so that it can be discussed. To report a security vulnerability, please do not open an issue: follow the `security policy <https://github.com/dschenck/easytree/blob/main/SECURITY.md>`_.

Setting up
----------

Fork and clone the repository, then install the package in editable mode with the development dependencies, with `uv <https://docs.astral.sh/uv/>`_
::

    uv sync

or with pip (version 25.1 or later)
::

    python -m pip install -e . --group dev

The :code:`dev` group installs :code:`pytest`, :code:`coverage` and :code:`ruff` (pinned, see below). The documentation dependencies are listed in :code:`docs/requirements.txt`.

Checks
------

Please run these before opening a pull request: they are all run by the continuous integration. The versions of the tools are pinned (in the :code:`lint` group of :code:`pyproject.toml` for ruff and mypy, and in :code:`docs/requirements.txt` for Sphinx and its theme and extensions), so that a new release of a tool cannot make unrelated pull requests fail. To upgrade a tool, change its pin and fix what it reports in the same pull request.

**Tests.** The tests are in :code:`tests/`: :code:`test_types.py` for :code:`easytree/types.py`, and :code:`test_utils.py` for :code:`easytree/utils.py`
::

    python -m pytest

The examples of the README and of the documentation are tests as well (:code:`tests/test_docs.py`), and must keep working. New behaviour needs tests, and so does a bug fix. The coverage of :code:`easytree` (with branches) is 100% and must stay so: the continuous integration fails below the threshold set in :code:`pyproject.toml`
::

    coverage run -m pytest
    coverage report

**Formatting.** The code is formatted with `ruff <https://docs.astral.sh/ruff/>`_ (default settings, targeting Python 3.8). The version is pinned in the :code:`lint` dependency group, as the formatting depends on it
::

    ruff format .

**Typing.** The package is typed (it ships :code:`py.typed`) and mypy should report no issue
::

    mypy easytree

**Documentation.** The documentation must build without any warning (the build on Read the Docs fails on warnings too)
::

    python -m pip install -r docs/requirements.txt
    python -m sphinx -W -b html docs docs/_build

Code
----

- The package supports Python 3.8 to 3.14. Do not use syntax or standard library features that are more recent than 3.8.
- :code:`easytree.dict` and :code:`easytree.list` shadow the builtins inside :code:`easytree/types.py`: refer to the builtins as :code:`builtins.dict` and :code:`builtins.list` there.
- Modules use :code:`from __future__ import annotations`, and all public functions and methods are annotated.
- The package has no dependencies.

Docstrings
----------

Docstrings use the `numpydoc <https://numpydoc.readthedocs.io/en/latest/format.html>`_ style (rendered by :code:`sphinx.ext.napoleon`), with the following conventions:

- no blank line between the entries of a :code:`Parameters`, :code:`Returns` or :code:`Raises` section;
- inline code is written with the :code:`:code:` role (not with single backticks);
- the examples (:code:`>>>`) are run by the tests: the outputs of a page may be pretty-printed (a Python value is compared to the actual one, so :code:`"` and :code:`'` do not matter), an example which raises is written with its traceback (:code:`Traceback (most recent call last):`, :code:`...`, then the exception), and an expression which returns a value shows it (e.g. :code:`append`).

Changelog
---------

Add a line to the :code:`Unreleased` section at the top of :code:`docs/contents/changelog.rst` for every change which is visible to users: new functionality, fixes, changes in behaviour. Documentation, test and tooling changes do not need an entry.

Releasing
---------

For maintainers.

1. In a pull request, change :code:`__version__` in :code:`easytree/__init__.py` (the only place where the version is defined), and rename the :code:`Unreleased` heading of the changelog to the version and its date, e.g. :code:`Version 1.1.0 (2026-12-25)`. New functionality bumps the minor version, fixes bump the patch version.
2. Once merged, publish a GitHub release from :code:`main`, with the tag :code:`vX.Y.Z` and the title :code:`Version X.Y.Z`. The notes are the changelog entries of the version.
3. Publishing the release runs the *Upload Python Package* workflow. It checks that the tag matches :code:`__version__`, builds the package, checks its metadata, runs the tests against the built wheel, and only then uploads it to PyPI, with a trusted publisher (no token or secret is involved: the project on PyPI trusts the :code:`publishing.yml` workflow and the :code:`pypi` environment of the GitHub repository). Check that the workflow succeeded and that the new version is listed on PyPI.

The GitHub actions and the documentation tools are kept up to date by Dependabot.
