"""
Core types of easytree: :code:`dict`, :code:`list` and :code:`undefined`.

Note that this module defines classes named :code:`dict` and :code:`list`,
which shadow the builtins within it. The builtin types are therefore always
referred to as :code:`builtins.dict` and :code:`builtins.list` here.
"""

from __future__ import annotations

import builtins
import copy
import sys
from typing import (
    Any,
    Callable,
    Iterable,
    Iterator,
    Mapping,
    Optional,
    SupportsIndex,
    Tuple,
)

import easytree


def _is_dunder(key: Any) -> bool:
    """
    Returns True if the key is the name of a special method (e.g. :code:`__deepcopy__`)
    """
    return isinstance(key, str) and len(key) > 4 and key[:2] == key[-2:] == "__"


class Unset:
    """
    Type of the :code:`unset` sentinel, which marks an argument that was not passed
    (as opposed to an argument explicitly set to :code:`None`)
    """

    def __repr__(self) -> str:
        return "<unset>"


unset = Unset()


def cast(value: Any, *, sealed: bool = False, frozen: bool = False) -> Any:
    """
    Convert a value to an easytree object, when possible, based on its type.

    - dict instances are cast to easytree.dict instances
    - list instances are cast to easytree.list instances
    - tuples and sets are rebuilt, with their items cast recursively
    - other types are returned as is, without further transformations

    If the value is already an easytree.dict or easytree.list with the requested
    sealed and frozen states, it is returned as is (i.e. it is not copied).

    Parameters
    ----------
    value : any
        the value to cast to an easytree type
    sealed : bool
        True if cast object is sealed, False otherwise
    frozen : bool
        True if cast object is frozen, False otherwise

    Returns
    -------
    cast : any
        the cast value, or value itself, as the case may be
    """
    if isinstance(value, (list, dict)):
        if (easytree.sealed(value) is sealed) and (easytree.frozen(value) is frozen):
            return value
        # version 0.2.1 - allow for subclassing of easytree.dict and easytree.list
        return type(value)(value, sealed=sealed, frozen=frozen)
    if isinstance(value, builtins.dict):
        return dict(value, sealed=sealed, frozen=frozen)
    if isinstance(value, builtins.list):
        return list(value, sealed=sealed, frozen=frozen)
    if isinstance(value, tuple):
        return tuple(cast(x, sealed=sealed, frozen=frozen) for x in value)
    if isinstance(value, set):
        return {cast(x, sealed=sealed, frozen=frozen) for x in value}
    return value


class list(builtins.list):
    """
    A list which casts the dicts and lists it contains to easytree types.

    Parameters
    ----------
    args : iterable, None
        an iterable of values

    sealed : bool
        True if list is sealed, False otherwise

    frozen : bool
        True if list is frozen, False otherwise

    Note
    ----
    Lists and dicts included or appended in the list
    are recursively sealed and frozen as per its containing parent.
    """

    def __init__(
        self,
        args: Optional[Iterable[Any]] = None,
        *,
        sealed: bool = False,
        frozen: bool = False,
    ) -> None:
        super().__init__(
            [cast(arg, sealed=sealed, frozen=frozen) for arg in (args or [])]
        )
        self._sealed = sealed
        self._frozen = frozen

    def __setitem__(self, key: Any, value: Any) -> None:  # type: ignore[override]
        """
        Set a value in the list at an index or slice

        If the value is a list or a dict, the value is cast to
        an :code:`easytree.list` or :code:`easytree.dict`

        Parameters
        ----------
        key : int, slice
            the index or slice of indices
        value : any
            the value

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is sealed or frozen
        """
        if self._frozen:
            raise TypeError("cannot set item on frozen easytree.list")
        if self._sealed:
            raise TypeError("cannot set item on sealed easytree.list")
        return super().__setitem__(
            key, cast(value, frozen=self._frozen, sealed=self._sealed)
        )

    def __delitem__(self, key: Any) -> None:
        """
        Delete an item from the list by its index

        Parameters
        ----------
        key : int, slice
            the index or slice of indices

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is sealed or frozen
        """
        if self._frozen:
            raise TypeError("cannot delete item from frozen easytree.list")
        if self._sealed:
            raise TypeError("cannot delete item from sealed easytree.list")
        return super().__delitem__(key)

    def __enter__(self) -> list:
        """
        For convenience, you can use a context manager to write to deeply
        nested trees.

        The context manager has no side effect.

        Returns
        -------
        self : list
            the list itself
        """
        return self

    def __exit__(self, *args: Any, **kwargs: Any) -> None:
        """
        Exit the context manager
        """
        pass

    def __reduce__(self) -> Any:
        """
        Pickling reducer
        """
        return self.__class__, (), self.__dict__, iter(self), None

    def __setstate__(self, state: Any) -> None:
        """
        Pickling setter
        """
        self.__dict__.update(state)

    def append(self, *args: Any, **kwargs: Any) -> Any:  # type: ignore[override]
        """
        Append a value to the list

        Note
        ---------
        The :code:`append` method can take either one positional argument or
        one-to-many named (keyword) arguments. If passed keyword
        arguments, the kwargs dictionary is added to the list as an
        :code:`easytree.dict`.

        Returns
        -------
        item : any
            the last added item

        Raises
        ------
        TypeError
            if the list is sealed or frozen
        ValueError
            if neither a value nor a set of kwargs is given

        Example
        -------
        >>> tree = easytree.list()                                # list node
        >>> tree.append("hello world")                            # simple append
        >>> tree.append(name="David", age=29)                     # call with kwargs
        >>> tree.append({"animal":"elephant", "country":"India"}) # call with dict
        >>> tree
        [
            "hello world",
            {
                "name": "David",
                "age": 29
            },
            {
                "animal": "elephant",
                "country": "India"
            }
        ]

        Note
        ---------
        The append method intentionally returns a reference to the last-added item.
        This allows for fluent code using the context manager.

        Example
        -------
        >>> chart = easytree.dict()
        >>> with chart.axes.append({}) as axis:
        ...     axis.title.text = "primary axis"
        >>> with chart.axes.append({}) as axis:
        ...     axis.title.text = "secondary axis"
        >>> chart
        {
            "axes": [
                {
                    "title": {
                        "text": "primary axis"
                    }
                },
                {
                    "title": {
                        "text": "secondary axis"
                    }
                }
            ]
        }
        """
        if self._frozen:
            raise TypeError("cannot append value to frozen easytree.list")
        if self._sealed:
            raise TypeError("cannot append value to sealed easytree.list")
        if (
            len(args) > 1
            or (len(args) != 0 and len(kwargs) != 0)
            or (len(args) == len(kwargs) == 0)
        ):
            raise ValueError(
                "append must take either one positional argument or one-to-many named arguments"
            )

        super().append(
            cast(args[0] if args else kwargs, sealed=self._sealed, frozen=self._frozen)
        )
        return self[len(self) - 1]

    def extend(self, other: Iterable[Any]) -> None:
        """
        Extend the list by appending all the items from another iterable.

        list or dict items from other are cast to :code:`easytree.list` or
        :code:`easytree.dict` values respectively.

        Parameters
        ----------
        other : iterable
            the other iterable

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is sealed or frozen
        """
        if self._frozen:
            raise TypeError("cannot extend frozen easytree.list")
        if self._sealed:
            raise TypeError("cannot extend sealed easytree.list")
        return super().extend(
            [cast(v, sealed=self._sealed, frozen=self._frozen) for v in other]
        )

    def insert(self, index: SupportsIndex, value: Any) -> None:
        """
        Insert an item into the list at a given position.

        If the value is a list or a dict, the value is cast to
        an :code:`easytree.list` or :code:`easytree.dict`

        Parameters
        ----------
        index : int
            the index at which to insert the value
        value : any
            the inserted value

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is sealed or frozen
        """
        if self._frozen:
            raise TypeError("cannot insert into frozen easytree.list")
        if self._sealed:
            raise TypeError("cannot insert into sealed easytree.list")
        return super().insert(
            index, cast(value, sealed=self._sealed, frozen=self._frozen)
        )

    def remove(self, x: Any) -> None:
        """
        Remove the first item from the list whose value is equal to x.

        Parameters
        ----------
        x : any
            the value to remove

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is sealed or frozen
        ValueError
            if there is no such item
        """
        if self._frozen:
            raise TypeError("cannot remove from frozen easytree.list")
        if self._sealed:
            raise TypeError("cannot remove from sealed easytree.list")
        return super().remove(x)

    def pop(self, *args: Any) -> Any:
        """
        Remove the item at the given position in the list,
        and return it.

        Parameters
        ----------
        index : int, optional
            the position of the item to remove (defaults to the last item)

        Returns
        -------
        item : any
            the popped item

        Raises
        ------
        TypeError
            if the list is sealed or frozen
        """
        if self._frozen:
            raise TypeError("cannot pop from frozen easytree.list")
        if self._sealed:
            raise TypeError("cannot pop from sealed easytree.list")
        return super().pop(*args)

    def clear(self) -> None:
        """
        Remove all items from the list.

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is sealed or frozen
        """
        if self._frozen:
            raise TypeError("cannot clear frozen easytree.list")
        if self._sealed:
            raise TypeError("cannot clear sealed easytree.list")
        return super().clear()

    def sort(  # type: ignore[override]
        self, *, key: Optional[Callable[[Any], Any]] = None, reverse: bool = False
    ) -> None:
        """
        Sort the items of the list in place

        Parameters
        ----------
        key : callable, optional
            a function of one argument used to extract a comparison key from each item
        reverse : bool
            True to sort in descending order, False otherwise

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is frozen
        """
        if self._frozen:
            raise TypeError("cannot sort frozen easytree.list")
        return super().sort(key=key, reverse=reverse)

    def reverse(self) -> None:
        """
        Reverse the elements of the list in place.

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is frozen
        """
        if self._frozen:
            raise TypeError("cannot reverse frozen easytree.list")
        return super().reverse()

    def copy(self) -> list:
        """
        Return a shallow copy of the list, which keeps its class
        and its sealed and frozen states

        Returns
        -------
        copy : list
            the new list
        """
        return self.__copy__()

    def __copy__(self) -> list:
        """
        Support for :code:`copy.copy`, which preserves
        the sealed and frozen states of the list
        """
        new = self.__class__()
        # bypass the checks of the (possibly frozen) new list
        builtins.list.extend(new, self)
        new.__dict__.update(self.__dict__)
        return new

    def __deepcopy__(self, memo: Any) -> list:
        """
        Support for :code:`copy.deepcopy`, which preserves
        the sealed and frozen states of the list
        """
        new = self.__class__()
        memo[id(self)] = new
        # bypass the checks of the (possibly frozen) new list
        builtins.list.extend(new, (copy.deepcopy(item, memo) for item in self))
        new.__dict__.update(copy.deepcopy(self.__dict__, memo))
        return new


class dict(builtins.dict):
    """
    A recursive dot-styled defaultdict.

    Reading a missing key (or attribute) returns an :code:`undefined` node, which
    is cast to a :code:`dict` or :code:`list` as soon as it is written to.
    The dicts and lists it contains are cast to easytree types.

    Parameters
    ----------
    args
        positional arguments, as accepted by the builtin :code:`dict`
    sealed : bool
        True if the dict is sealed (no new keys), False otherwise
    frozen : bool
        True if the dict is frozen (read-only), False otherwise
    kwargs
        keyword arguments, as accepted by the builtin :code:`dict`

    Note
    ----
    Dicts and lists included in the dict are recursively sealed and frozen
    as per their containing parent.
    """

    def __init__(
        self, *args: Any, sealed: bool = False, frozen: bool = False, **kwargs: Any
    ) -> None:
        super().__init__(
            {
                k: cast(v, sealed=sealed, frozen=frozen)
                for k, v in builtins.dict(*args, **kwargs).items()
            }
        )
        self._sealed: bool = sealed
        self._frozen: bool = frozen

    def __getitem__(self, key: Any) -> Any:
        """
        Returns a value at a key, or :code:`undefined` if
        key does not exist

        Raises
        ------
        KeyError
            if the dict is frozen or sealed, and the key does not
            exist in the dict
        """
        try:
            return super().__getitem__(key)
        except KeyError:
            if self._frozen:
                raise KeyError(
                    f"frozen easytree.dict has no value for '{key}'"
                ) from None
            if self._sealed:
                raise KeyError(
                    f"sealed easytree.dict has no value for '{key}'"
                ) from None
        return undefined(parent=self, key=key)

    def __setitem__(self, key: Any, value: Any) -> None:
        """
        Set a value at a key

        Returns
        -------
        None

        Raises
        ------
        KeyError
            if the dict is frozen, or if the dict is sealed and the key does not exist in the dict
        """
        if self._frozen:
            raise KeyError(f"cannot define value for '{key}' on frozen easytree.dict")
        if self._sealed and key not in self:
            raise KeyError(f"cannot define value for '{key}' on sealed easytree.dict")
        super().__setitem__(key, value)

    def __getattr__(self, key: str) -> Any:
        """
        Returns a value at a key, or :code:`undefined` if
        key does not exist

        Note
        ----
        if key is :code:`_frozen` or :code:`_sealed`,
        then the instance is an instance of a subclass
        to :code:`easytree.dict` which overrode the
        default :code:`__init__`

        Special method names (e.g. :code:`__deepcopy__`) which are not keys of
        the dict are never turned into :code:`undefined` nodes, such that protocols
        which look for optional special methods (:code:`copy`, :code:`pickle`...)
        work as expected.

        Raises
        ------
        AttributeError
            if the key is the name of a special method which does not exist, or
            if the dict is frozen and the key does not exist in the dict, or
            if the dict is sealed and the key does not exist in the dict
        """
        try:
            return super().__getitem__(key)
        except KeyError:
            if key in ["_frozen", "_sealed"]:
                return False  # if subclass overrides the init (see note)
            if _is_dunder(key):
                raise AttributeError(
                    f"'{self.__class__.__name__}' object has no attribute '{key}'"
                ) from None
            if self._frozen:
                raise AttributeError(
                    f"frozen easytree.dict has no attribute '{key}'"
                ) from None
            if self._sealed:
                raise AttributeError(
                    f"sealed easytree.dict has no attribute '{key}'"
                ) from None
        return undefined(parent=self, key=key)

    def __setattr__(self, key: str, value: Any) -> None:
        """
        Sets a value at a key, recursively casting the value
        to a :code:`easytree.dict` or :code:`easytree.list`.

        Raises
        ------
        AttributeError
            if the dict is frozen, or if the dict is sealed and the key does not exist in the dict
        """
        if key in ["_sealed", "_frozen"]:
            return super().__setattr__(key, value)
        if self._frozen:
            raise AttributeError(
                f"cannot set attribute '{key}' on frozen easytree.dict"
            )
        if self._sealed and key not in self:
            raise AttributeError(
                f"cannot define attribute '{key}' on sealed easytree.dict"
            )
        self[key] = cast(value, sealed=self._sealed, frozen=self._frozen)

    def __delattr__(self, key: str) -> None:
        """
        Remove an attribute

        Raises
        ------
        AttributeError
            if the dict is frozen or sealed
        """
        if self._frozen:
            raise AttributeError(
                f"cannot delete attribute '{key}' from frozen easytree.dict"
            )
        if self._sealed:
            raise AttributeError(
                f"cannot delete attribute '{key}' from sealed easytree.dict"
            )
        del self[key]

    def __delitem__(self, key: Any) -> None:
        """
        Delete a key and its value

        Raises
        ------
        AttributeError
            if the dict is frozen or sealed
        KeyError
            if the key does not exist
        """
        if self._frozen:
            raise AttributeError(f"cannot delete key '{key}' from frozen easytree.dict")
        if self._sealed:
            raise AttributeError(f"cannot delete key '{key}' from sealed easytree.dict")
        super().__delitem__(key)

    def clear(self) -> None:
        """
        Remove all items from the dict

        Raises
        ------
        AttributeError
            if the dict is frozen or sealed
        """
        if self._frozen:
            raise AttributeError("Cannot clear frozen easytree.dict")
        if self._sealed:
            raise AttributeError("Cannot clear sealed easytree.dict")
        super().clear()

    def __reduce__(self) -> Any:
        """
        Pickling
        """
        return self.__class__, (), self.__dict__, None, iter(self.items())

    def copy(self) -> dict:
        """
        Return a shallow copy of the dict, which keeps its class
        and its sealed and frozen states

        Returns
        -------
        copy : dict
            the new dict
        """
        return self.__copy__()

    def __copy__(self) -> dict:
        """
        Support for :code:`copy.copy`, which preserves
        the sealed and frozen states of the dict
        """
        new = self.__class__()
        # bypass the checks of the (possibly frozen) new dict
        builtins.dict.update(new, self)
        new.__dict__.update(self.__dict__)
        return new

    def __deepcopy__(self, memo: Any) -> dict:
        """
        Support for :code:`copy.deepcopy`, which preserves
        the sealed and frozen states of the dict
        """
        new = self.__class__()
        memo[id(self)] = new
        for key, value in self.items():
            # bypass the checks of the (possibly frozen) new dict
            builtins.dict.__setitem__(
                new, copy.deepcopy(key, memo), copy.deepcopy(value, memo)
            )
        new.__dict__.update(copy.deepcopy(self.__dict__, memo))
        return new

    def __setstate__(self, state: Any) -> None:
        """
        Unpickling
        """
        self.__dict__.update(state)

    def setdefault(  # type: ignore[override]
        self,
        key: Any,
        default: Any = unset,
        *,
        ondefault: Optional[Callable[[Any], Any]] = None,
    ) -> Any:
        """
        Insert key with a value of default if key is not in the dictionary.

        Return the value for key if key is in the dictionary, else default.

        Parameters
        ----------
        key : any
            the key
        default : any
            the default value to insert if the key does not exist (None if neither
            :code:`default` nor :code:`ondefault` is passed)
        ondefault : callable, optional
            a function which is given the key, and returns the default value to insert
            if the key does not exist. It is only called if the key does not exist
            (and if the dict is neither frozen nor sealed), and cannot be combined
            with :code:`default`.

        Raises
        ------
        TypeError
            if both :code:`default` and :code:`ondefault` are passed
        AttributeError
            if the dict is frozen, or if the dict is sealed and the key does not exist in the dict

        Example
        -------
        >>> tree = easytree.dict()
        >>> tree.setdefault("name", ondefault=lambda key: key.upper())
        'NAME'
        >>> tree
        {'name': 'NAME'}

        Note
        ----
        If :code:`ondefault` raises an exception, the dict is left unchanged.
        :code:`ondefault` must not modify the dict.
        """
        if default is not unset and ondefault is not None:
            raise TypeError(
                "setdefault() takes either 'default' or 'ondefault', not both"
            )
        if key not in self:
            if self._frozen:
                raise AttributeError(f"Cannot set '{key}' on frozen easytree.dict")
            if self._sealed and key not in self:
                raise AttributeError(f"Cannot set '{key}' on sealed easytree.dict")
            if ondefault is not None:
                value = ondefault(key)
            else:
                value = None if default is unset else default
            return super().setdefault(
                key, cast(value, sealed=self._sealed, frozen=self._frozen)
            )
        return self[key]

    def get(  # type: ignore[override]
        self,
        key: Any,
        default: Any = unset,
        *,
        ondefault: Optional[Callable[[Any], Any]] = None,
    ) -> Any:
        """
        Get item by key, if it exists; otherwise, return default

        If key is list, recursively traverses the tree

        Parameters
        ----------
        key : hashable, list[hashable]
            the key (or path of keys)
        default : any
            the value to return if the key does not exist (None if neither
            :code:`default` nor :code:`ondefault` is passed)
        ondefault : callable, optional
            a function which is given the key (or the path of keys exactly as it was
            passed), and returns the value to return if the key does not exist.
            It is only called if the key does not exist, and cannot be combined
            with :code:`default`. The value is not stored in the dict.

        Returns
        -------
        value : any

        Raises
        ------
        TypeError
            if both :code:`default` and :code:`ondefault` are passed

        Example
        -------
        >>> person = easytree.dict({"age":31, "friends":[{"firstname":"Michael"}]})
        >>> person.get("age")
        31
        >>> person.get("address")
        None
        >>> person.get(["friends",0,"firstname"])
        'Michael'
        >>> person.get(["friends",1,"firstname"])
        None
        >>> person.get(["friends",0,"avatar"],"N/A")
        'N/A'
        >>> person.get("address", ondefault=lambda key: f"no {key}")
        'no address'
        """
        if default is not unset and ondefault is not None:
            raise TypeError("get() takes either 'default' or 'ondefault', not both")

        value: Any
        if isinstance(key, builtins.list):
            value = unset
            if len(key) > 0:
                value = self
                for item in key:
                    try:
                        value = value[item]
                    except (KeyError, IndexError):
                        value = unset
                    if value is unset or isinstance(value, undefined):
                        value = unset
                        break
        else:
            value = super().get(key, unset)

        if value is unset:
            if ondefault is not None:
                return ondefault(key)
            return None if default is unset else default
        return value

    @classmethod
    def fromkeys(cls, keys: Iterable[Any], value: Any) -> dict:  # type: ignore[override]
        """
        Create a dict from an iterable of keys and a fixed value

        Parameters
        ----------
        keys : iterable
            the keys
        value : any
            the value assigned to every key
        """
        return super().fromkeys(keys, cast(value))  # type: ignore[return-value]

    def update(self, other: Mapping[Any, Any]) -> None:  # type: ignore[override]
        """
        Update the dict from keys and values of another mapping
        object

        Parameters
        ----------
        other : mapping
            other dictionary

        Raises
        ------
        AttributeError
            if the dict is frozen, or if the dict is sealed and a key of other does not exist in the dict
        """
        if self._frozen:
            raise AttributeError("Cannot update frozen easytree.dict")
        if self._sealed:
            if any(key not in self for key in other):
                raise AttributeError("Cannot update sealed easytree.dict with new keys")
        return super().update(
            {
                k: cast(v, sealed=self._sealed, frozen=self._frozen)
                for k, v in other.items()
            }
        )

    def popitem(self) -> Tuple[Any, Any]:
        """
        Remove and return the last item (key, value pair)
        inserted into the dictionary

        Raises
        ------
        KeyError
            if the dict is empty

        AttributeError
            if the dict is frozen
            if the dict is sealed
        """
        if self._frozen:
            raise AttributeError("Cannot popitem from frozen easytree.dict")
        if self._sealed:
            raise AttributeError("Cannot popitem from sealed easytree.dict")
        return super().popitem()

    def pop(self, *args: Any) -> Any:
        """
        Remove and return an element from a dictionary
        having the given key.

        Parameters
        ----------
        key : any
            the key to pop
        default : any
            the default value, if the key does not exist

        Raises
        ------
        KeyError
            if the given key does not exist, and no default value is given

        AttributeError
            if the dict is frozen, or if the dict is sealed
        """
        if self._frozen:
            raise AttributeError("Cannot pop from frozen easytree.dict")
        if self._sealed:
            raise AttributeError("Cannot pop from sealed easytree.dict")
        return super().pop(*args)

    def __enter__(self) -> dict:
        """
        Context manager

        Returns
        -------
        self : dict
            a reference to self
        """
        return self

    def __exit__(self, exc_type: Any, exc_value: Any, exc_traceback: Any) -> None:
        """
        Context manager
        """
        pass


class undefined:
    """
    Undefined node

    The undefined node can be dynamically cast as a :code:`dict` or :code:`list` node depending on
    mutations called on it (e.g. setting an item, setting at attribute, sorting)

    Parameters
    ----------
    key : hashable
        the key of the undefined value in its parent
    parent : list, dict
        the containing parent

    Example
    -------
    .. code-block::

        >>> import easytree

        >>> person = easytree.dict()
        >>> person.address
        <undefined 'address'>

        >>> person.address.country
        <undefined 'country'>

        >>> person.address.country = "United States"
        >>> person.address.country
        "United States"

        >>> person
        {"address": {"country": "United States"}}
    """

    def __init__(self, parent: Any, key: Any) -> None:
        self._key = key
        self._parent = parent

    @property
    def _frozen(self) -> bool:
        """
        Returns True if parent is frozen (read-only)
        """
        return self._parent._frozen

    @property
    def _sealed(self) -> bool:
        """
        Returns True if parent is sealed (read-only)
        """
        return self._parent._sealed

    def _cast(self, type: Any) -> Any:
        """
        Casts to the desired type (dict or list), unless it has already been cast.
        """
        if isinstance(self._parent, undefined):
            self._parent = self._parent._cast(dict)

        if self._key not in self._parent:
            self._parent[self._key] = type(sealed=self._sealed, frozen=self._frozen)

        if not isinstance(self._parent[self._key], type):
            raise TypeError(
                f"undefined node '{self._key}' already cast as a '{'dict' if type is list else 'list'}' node"
            )

        return self._parent[self._key]

    def __enter__(self) -> Any:
        """
        Return self (read-only)
        """
        if isinstance(self._parent, undefined):
            return self
        if isinstance(self._parent[self._key], undefined):
            return self
        return self._parent[self._key]

    def __exit__(self, *args: Any, **kwargs: Any) -> None:
        """
        Context manager
        """
        pass

    def __len__(self) -> int:
        """
        Return length of node (read-only)
        """
        if isinstance(self._parent, undefined):
            return 0
        if isinstance(self._parent[self._key], undefined):
            return 0
        return len(self._parent[self._key])

    def __repr__(self) -> str:
        """
        Return representation (read-only)
        """
        if isinstance(self._parent, undefined):
            return f"<undefined '{self._key}'>"
        if isinstance(self._parent[self._key], undefined):
            return f"<undefined '{self._key}'>"
        return repr(self._parent[self._key])

    def __bool__(self) -> bool:
        """
        Return the truthy value of the node (read-only)
        """
        if isinstance(self._parent, undefined):
            return False
        if isinstance(self._parent[self._key], undefined):
            return False
        return bool(self._parent[self._key])

    def __getitem__(self, key: Any) -> Any:
        """
        Return a new undefined node (read-only)
        """
        if isinstance(self._parent, undefined):
            return undefined(parent=self, key=key)
        if isinstance(self._parent[self._key], undefined):
            return undefined(parent=self, key=key)
        return self._parent[self._key][key]

    def __getattr__(self, key: str) -> Any:
        """
        Return a new undefined node (read-only)

        Raises
        ------
        AttributeError
            if the key is the name of a special method
        """
        if _is_dunder(key):
            raise AttributeError(
                f"'{self.__class__.__name__}' object has no attribute '{key}'"
            )
        return self[key]

    def __setitem__(self, key: Any, value: Any) -> None:
        """
        Cast as dict and set a value at a key

        Returns
        -------
        None
        """
        self._cast(dict)[key] = value

    def __setattr__(self, key: str, value: Any) -> None:
        """
        Set a value at a key, casting the
        undefined value to a dict value

        Returns
        -------
        None
        """
        if key in ["_key", "_parent"]:
            return super().__setattr__(key, value)
        self[key] = value

    def __contains__(self, value: Any) -> bool:
        """
        Return False (read-only)
        """
        if isinstance(self._parent, undefined):
            return False
        if isinstance(self._parent[self._key], undefined):
            return False
        return value in self._parent[self._key]

    def __iter__(self) -> Iterator[Any]:
        """
        Iterate over as a list (read-only)
        """
        if isinstance(self._parent, undefined):
            return iter([])
        if isinstance(self._parent[self._key], undefined):
            return iter([])
        return iter(self._parent[self._key])

    def append(self, *args: Any, **kwargs: Any) -> Any:
        """
        Cast as list and append value
        """
        return self._cast(list).append(*args, **kwargs)

    def extend(self, other: Iterable[Any]) -> None:
        """
        Cast as list and extend with other
        """
        return self._cast(list).extend(other)

    def insert(self, index: SupportsIndex, value: Any) -> None:
        """
        Cast as list and insert value at index

        Parameters
        ----------
        index : int
            the index
        value : any
            the value
        """
        return self._cast(list).insert(index, value)

    def remove(self, x: Any) -> None:
        """
        Remove the first item from the list whose value is equal to x.

        If the node is undefined, there is no such item: a :code:`ValueError` is raised,
        and the node is left undefined (it is not cast as a list).

        Parameters
        ----------
        x : any
            the value to remove

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is sealed or frozen
        ValueError
            if there is no such item
        """
        if isinstance(self._parent, undefined):
            raise ValueError(f"{x} is not in the undefined node")
        if isinstance(self._parent[self._key], undefined):
            raise ValueError(f"{x} is not in the undefined node")
        return self._cast(list).remove(x)

    def sort(
        self, *, key: Optional[Callable[[Any], Any]] = None, reverse: bool = False
    ) -> None:
        """
        Cast as list and sort the items in place

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is frozen
        """
        return self._cast(list).sort(key=key, reverse=reverse)

    def reverse(self) -> None:
        """
        Cast as list and reverse the elements in place.

        Returns
        -------
        None

        Raises
        ------
        TypeError
            if the list is frozen
        """
        return self._cast(list).reverse()

    def count(self, value: Any) -> int:
        """
        Return number of occurrences of value (read-only).
        """
        if isinstance(self._parent, undefined):
            return 0
        if isinstance(self._parent[self._key], undefined):
            return 0
        return self._parent[self._key].count(value)

    def index(self, value: Any, start: int = 0, stop: int = sys.maxsize) -> int:
        """
        Return first index of value (read-only)
        """
        if isinstance(self._parent, undefined):
            raise ValueError(f"{value} is not in the undefined node")
        if isinstance(self._parent[self._key], undefined):
            raise ValueError(f"{value} is not in the undefined node")
        return self._parent[self._key].index(value, start, stop)

    def keys(self) -> Any:
        """
        Return the keys of the node, which are empty if the node is undefined (read-only)
        """
        if isinstance(self._parent, undefined):
            return dict().keys()
        if isinstance(self._parent[self._key], undefined):
            return dict().keys()
        return self._parent[self._key].keys()

    def values(self) -> Any:
        """
        Return the values of the node, which are empty if the node is undefined (read-only)
        """
        if isinstance(self._parent, undefined):
            return dict().values()
        if isinstance(self._parent[self._key], undefined):
            return dict().values()
        return self._parent[self._key].values()

    def items(self) -> Any:
        """
        Return the items of the node, which are empty if the node is undefined (read-only)
        """
        if isinstance(self._parent, undefined):
            return dict().items()
        if isinstance(self._parent[self._key], undefined):
            return dict().items()
        return self._parent[self._key].items()

    def get(
        self,
        key: Any,
        default: Any = unset,
        *,
        ondefault: Optional[Callable[[Any], Any]] = None,
    ) -> Any:
        """
        Return default value (read-only)

        Parameters
        ----------
        key : hashable
            the key to look-up
        default : any
            the default value if the key does not exist
        ondefault : callable, optional
            a function which is given the key, and returns the default value
            if the key does not exist (cannot be combined with :code:`default`)

        Raises
        ------
        TypeError
            if both :code:`default` and :code:`ondefault` are passed
        """
        if isinstance(self._parent, undefined) or isinstance(
            self._parent[self._key], undefined
        ):
            # nothing to look up: an empty dict applies the default value rules
            return dict().get(key, default, ondefault=ondefault)
        return self._parent[self._key].get(key, default, ondefault=ondefault)

    def setdefault(
        self,
        key: Any,
        default: Any = unset,
        *,
        ondefault: Optional[Callable[[Any], Any]] = None,
    ) -> Any:
        """
        Cast as dict and insert default value at key

        Parameters
        ----------
        key : hashable
            the key to look-up
        default : any
            the default value if the key does not exist
        ondefault : callable, optional
            a function which is given the key, and returns the default value
            if the key does not exist (cannot be combined with :code:`default`).
            If the node has not been created yet, :code:`ondefault` is called
            before any node is created, such that nothing is created if it raises.

        Raises
        ------
        TypeError
            if both :code:`default` and :code:`ondefault` are passed
        """
        if default is not unset and ondefault is not None:
            raise TypeError(
                "setdefault() takes either 'default' or 'ondefault', not both"
            )
        if ondefault is not None and not self._frozen and not self._sealed:
            node = (
                None if isinstance(self._parent, undefined) else self._parent[self._key]
            )
            if isinstance(node, dict):
                return node.setdefault(key, ondefault=ondefault)
            if node is None or isinstance(node, undefined):
                default, ondefault = ondefault(key), None
        return self._cast(dict).setdefault(key, default, ondefault=ondefault)

    def update(self, other: Mapping[Any, Any]) -> None:
        """
        Cast as dict and insert items from other

        Parameters
        ----------
        other : mapping
            other dictionary
        """
        return self._cast(dict).update(other)

    def popitem(self) -> Tuple[Any, Any]:
        """
        Remove and return the last item (key, value pair) inserted into the dictionary

        If the node is undefined, it is empty: a :code:`KeyError` is raised,
        and the node is left undefined (it is not cast as a dict).

        Raises
        ------
        KeyError
            if the dict is empty, or if the node is undefined

        AttributeError
            if the dict is frozen
            if the dict is sealed
        """
        if isinstance(self._parent, undefined):
            raise KeyError("popitem(): undefined node is empty")
        if isinstance(self._parent[self._key], undefined):
            raise KeyError("popitem(): undefined node is empty")
        return self._cast(dict).popitem()

    def pop(self, *args: Any) -> Any:
        """
        If the node has been cast as a dict:
            remove and return the item under the given key (first argument), otherwise the default

        If the node has been cast as a list:
            remove and return the item at the given position in the list

        Otherwise, raise a KeyError (unless a default value is given)
        """
        if isinstance(self._parent, undefined):
            if len(args) == 2:
                return args[1]
            raise KeyError("Unable to pop from undefined node")

        if isinstance(self._parent[self._key], undefined):
            if len(args) == 2:
                return args[1]
            raise KeyError("Unable to pop from undefined node")

        return self._parent[self._key].pop(*args)
