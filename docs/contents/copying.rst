Copying
=======

Trees can be copied with the standard :code:`copy` module, or with the :code:`copy` method of :code:`easytree.dict` and :code:`easytree.list`. 
A copy has the same class as the original tree (subclasses included), and keeps its sealed and frozen states.

Shallow copies
--------------

:code:`copy.copy` and the :code:`copy` method create a new tree which shares its nested nodes with the original tree. Only the first level is independent.
:: 

    >>> import copy
    >>> tree = easytree.dict({"name": "Bob", "address": {"city": "New York"}})
    >>> other = copy.copy(tree)  # or tree.copy()
    >>> other.name = "Alice"
    >>> tree.name
    'Bob'
    >>> other.address is tree.address
    True

Deep copies
-----------

:code:`copy.deepcopy` creates a fully independent tree.
:: 

    >>> other = copy.deepcopy(tree)
    >>> other.address.city = "Los Angeles"
    >>> tree.address.city
    'New York'

Sealed and frozen trees
-----------------------

A copy of a frozen tree is itself frozen, and so are the nodes it contains. The same goes for sealed trees.

To get an editable version of a frozen tree, use :code:`easytree.unfreeze` (or :code:`easytree.unseal` for a sealed tree). These functions return a new, independent tree and leave the original tree untouched.
:: 

    >>> frozen = easytree.freeze({"name": "Bob", "address": {"city": "New York"}})
    >>> easytree.frozen(copy.deepcopy(frozen))
    True
    >>> editable = easytree.unfreeze(frozen)
    >>> editable.address.city = "Los Angeles"
    >>> frozen.address.city
    'New York'

Subclasses
----------

To copy a subclass, easytree creates a new instance by calling the class without any argument, as :code:`pickle` does. 
If you override :code:`__init__`, make sure that it can be called without arguments (see :doc:`subclassing`).
