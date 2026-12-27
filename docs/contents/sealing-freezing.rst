Sealing and freezing 
=====================================
While :code:`easytree` makes it easy to create deeply-nested trees, it can also make it error prone when reading back properties. 
Sealing and freezing protect trees by restricting some or all mutations to a tree. 

+-----------------------+---------+--------+--------+
|                       | default | sealed | frozen |
+=======================+=========+========+========+
| read an existing node | ✅      | ✅     | ✅     |
+-----------------------+---------+--------+--------+
| create a new node     | ✅      | ❌     | ❌     |
+-----------------------+---------+--------+--------+
| edit a node           | ✅      | ✅     | ❌     |
+-----------------------+---------+--------+--------+
| delete a node         | ✅      | ❌     | ❌     |
+-----------------------+---------+--------+--------+


Sealing
************************************
Sealing a tree prevents the user from accidentally creating new nodes; it does allow to edit leaf values. 
::

    >>> person = easytree.dict({"name":"Bob", "address":{"city":"New York"}}, sealed=True)
    >>> person.name = "Alice" # you can still edit leaf values
    >>> person.adress.city    # typo spelling address
    Traceback (most recent call last):
      ...
    AttributeError: sealed easytree.dict has no attribute 'adress'


You can :code:`seal` and :code:`unseal` a tree with the dedicated root-level functions. These functions are not in-place: they return a sealed (or unsealed) version of the tree, leaving the original tree untouched.

.. note::
    Sealing and freezing are exclusive: :code:`easytree.seal` returns a tree which is sealed but *not* frozen, and :code:`easytree.freeze` returns a tree which is frozen but *not* sealed. A tree which already is in the requested state is returned as is, without being copied.

Freezing
************************************
Freezing a tree prevents the user from accidentally creating new nodes or changing existing nodes. 
:: 

    >>> person = easytree.dict({"name":"Bob", "address":{"city":"New York"}}, frozen=True)
    >>> person.address.city = "Los Angeles"
    Traceback (most recent call last):
      ...
    AttributeError: cannot set attribute 'city' on frozen easytree.dict

You can :code:`freeze` and :code:`unfreeze` a tree with the dedicated root-level functions. These functions are not in-place: they return a frozen (or unfrozen) version of the tree, leaving the original tree untouched.
:: 

    >>> person = easytree.freeze({"name":"Bob", "address":{"city":"New York"}})
    >>> person.address.city = "Los Angeles"
    Traceback (most recent call last):
      ...
    AttributeError: cannot set attribute 'city' on frozen easytree.dict
