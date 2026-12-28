Changelog
=====================================
The source code is hosted and maintained on `github <https://github.com/dschenck/easytree/>`_.

Version 1.1.1 (2026-12-28)
--------------------------
    - fixed the wheel installing a top-level :code:`tests` package alongside :code:`easytree`
    - added project URLs (source, documentation, issues, changelog), keywords and classifiers (supported Python versions, typed) to the package metadata
    - the sdist now includes the tests, the documentation sources, the contributing guide and the license

Version 1.1.0 (2026-12-25)
--------------------------
    - added an :code:`ondefault` argument to :code:`dict.get` and :code:`dict.setdefault`: a callable which is given the key and returns the default value, and which is only called if the key does not exist
    - the :code:`default` argument of :code:`dict.setdefault` is now optional (it defaults to :code:`None`), as with the builtin :code:`dict`
    - added type annotations and a :code:`py.typed` marker
    - corrected and completed docstrings and documentation examples
    - corrected a typo in the error message raised when defining a new key on a sealed :code:`easytree.dict`
    - fixed :code:`copy.copy` and :code:`copy.deepcopy`, which failed on :code:`easytree.dict` (special method names are no longer turned into undefined nodes), and which now preserve the sealed and frozen states
    - fixed :code:`del tree[key]` and :code:`tree.clear()`, which could mutate frozen and sealed dicts (they now raise :code:`AttributeError`)
    - fixed :code:`dict.get` consuming the list of keys passed to it
    - fixed :code:`dict.copy`, which returned a builtin :code:`dict`; :code:`dict.copy`, :code:`list.copy` and :code:`copy.copy` now keep the class (including subclasses) and the sealed and frozen states
    - fixed :code:`popitem` and :code:`remove` on an :code:`undefined` node, which cast the node (and its undefined parents) as an empty dict or list before raising; they now raise without creating anything

Version 1.0.1 (2026-02-07)
--------------------------
    - fixed a bug where :code:`undefined.pop` would not work on undefined nodes

Version 1.0.0 (2024-11-12)
--------------------------
    - removed deprecated :code:`easytree.Tree` class 
    - removed deprecated :code:`easytree.Node` class alias 
    - removed deprecated :code:`easytree.new` function
    - removed deprecated :code:`easytree.load` function
    - removed deprecated :code:`easytree.loads` function
    - removed deprecated :code:`easytree.dump` function
    - removed deprecated :code:`easytree.dumps` function
    - removed deprecated :code:`easytree.serialize` function
    - fixed bug on :code:`easytree.undefined.get`

Version 0.2.4 (2023-11-25)
--------------------------
    - fixed a bug where :code:`dict.setdefault` would never set the default value

Version 0.2.3 (2023-09-14)
--------------------------
    - maintain backward compatability with Python 3.6 and 3.7
    
Version 0.2.2 (2023-09-14)
--------------------------
    - add missing methods to :code:`undefined` class
    - correct `bug #7 <https://github.com/dschenck/easytree/issues/7>`_

Version 0.2.1 (2023-09-09)
--------------------------
    - optimize recursive casting
    - allow for subclassing of :code:`easytree.dict` and :code:`easytree.list`

Version 0.2.0 (2023-06-14)
--------------------------
    - refactored library to create :code:`dict` and :code:`list` objects

Version 0.1.13 (2023-04-25)
-------------------------------------
    - added :code:`type` function to help distinguish between node types (in lieu of :code:`isinstance`)

Version 0.1.12 (2022-02-14)
-------------------------------------
    - added missing methods to perfectly ducktype dict (:code:`items`, :code:`keys`, :code:`values`, :code:`pop` and :code:`update`)
    - added :code:`deepget` method to query deeply in a tree

Version 0.1.11 (2021-09-30)
-------------------------------------
    - added support for pickling and unpickling

Version 0.1.10 (2021-07-03)
-------------------------------------
    - removed AmbiguityError when casting undefined node to dict node with integers

Version 0.1.9 (2021-06-21)
-------------------------------------
    - fixed bug in complex inheritence

Version 0.1.8 (2021-06-13)
-------------------------------------
    - formatted code using `Black <https://github.com/psf/black>`_
    - added convenience i/o functions (e.g. :code:`load` and :code:`dump`)
    - added support for :code:`abc.KeysView` and :code:`abc.ValuesView` values
    - merged root and node classes
    - refactored :code:`__value__` attribute to :code:`_value`
    - added support for freezing and sealing trees

Version 0.1.7 (2021-05-01)
-------------------------------------
    - passing an :code:`easytree.Tree` object as an instanciation argument will copy the tree
    - added support for list slicing in list nodes
    - improved error messages
    - removed unncessary code in append method
    - factored out constants
    - :code:`repr` now delegates to underlying value
    - addressed ipython canary
    - added :code:`get` method for dict nodes
    - implemented :code:`__delitem__`, :code:`__delattr__` and :code:`__bool__`

Version 0.1.6 (2020-08-16)
-------------------------------------
    - fixed a bug where overriding an attribute would fail if it was already in the node

Version 0.1.5 (2020-08-08)
-------------------------------------
    - refactored the :code:`Tree` object into a :code:`Tree` and :code:`Node` object
    - removed the :code:`__new__` from the :code:`Tree` root object to allow for inheritence

Version 0.1.4 (2020-08-05)
-------------------------------------
    - added context manager to return a reference to itself
    - addressed infinite recursion in :code:`__getattr__`
    - :code:`append` now returns a reference to last added node, if it is a node

Version 0.1.3 (2020-08-04)
-------------------------------------
    - added the :code:`serialize` method to the tree

Version 0.1.2 (2020-08-03)
-------------------------------------
    - overrode the :code:`__new__` method to filter out primitive and object types
    - added ability to check for contains

Version 0.1.1 (2020-08-02)
-------------------------------------
    - added ability to :code:`append` dictionary using keyword arguments
    - added ability to iterate over a tree
    - added ability to compute the length of a tree (for list nodes and dict nodes)
