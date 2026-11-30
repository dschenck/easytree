"""
Functions to seal, freeze and inspect easytree trees.
"""

from __future__ import annotations

import builtins
from typing import Union

from .types import dict, list, cast


def frozen(tree: Union[dict, list]) -> bool:
    """
    Returns :code:`True` if the tree is frozen

    Parameters
    ----------
    tree : dict | list
        an :code:`easytree.dict` or an :code:`easytree.list`

    Returns
    -------
    bool

    Raises
    ------
    TypeError
        if the tree is not an :code:`easytree.dict` or an :code:`easytree.list`
    """
    if not isinstance(tree, (dict, list)):
        raise TypeError(
            f"Expected tree to be instance of easytree.dict or easytree.list, received {type(tree).__name__}"
        )
    return tree._frozen


def freeze(
    tree: Union[builtins.dict, builtins.list]
) -> Union[dict, list]:
    """
    Returns a frozen version of the tree

    The returned tree is frozen and *not* sealed: the sealed state of the
    tree, if any, is not preserved. If the tree is already frozen (and not sealed),
    it is returned as is, without being copied.

    Parameters
    ----------
    tree : dict | list
        an :code:`easytree.dict`, an :code:`easytree.list`, or a builtin
        :code:`dict` or :code:`list`

    Returns
    -------
    frozen : dict | list

    Raises
    ------
    TypeError
        if the tree is not a list or a dict
    """
    if not isinstance(tree, (dict, list, builtins.dict, builtins.list)):
        raise TypeError(
            f"Expected tree to be instance of easytree.dict or easytree.list, received {type(tree).__name__}"
        )
    return cast(tree, frozen=True)


def unfreeze(
    tree: Union[builtins.dict, builtins.list]
) -> Union[dict, list]:
    """
    Returns an unfrozen version of the tree

    The returned tree is neither frozen nor sealed. If the tree is already
    neither frozen nor sealed, it is returned as is, without being copied.

    Parameters
    ----------
    tree : dict | list
        an :code:`easytree.dict`, an :code:`easytree.list`, or a builtin
        :code:`dict` or :code:`list`

    Returns
    -------
    unfrozen : dict | list

    Raises
    ------
    TypeError
        if the tree is not a list or a dict
    """
    if not isinstance(tree, (dict, list, builtins.dict, builtins.list)):
        raise TypeError(
            f"Expected tree to be instance of easytree.dict or easytree.list, received {type(tree).__name__}"
        )
    return cast(tree, frozen=False)


def sealed(tree: Union[dict, list]) -> bool:
    """
    Returns :code:`True` if the tree is sealed

    Parameters
    ----------
    tree : dict | list
        an :code:`easytree.dict` or an :code:`easytree.list`

    Returns
    -------
    bool

    Raises
    ------
    TypeError
        if the tree is not an :code:`easytree.dict` or an :code:`easytree.list`
    """
    if not isinstance(tree, (dict, list)):
        raise TypeError(
            f"Expected tree to be instance of easytree.dict or easytree.list, received {type(tree).__name__}"
        )
    return tree._sealed


def seal(
    tree: Union[builtins.dict, builtins.list]
) -> Union[dict, list]:
    """
    Returns a sealed version of the tree

    The returned tree is sealed and *not* frozen: the frozen state of the
    tree, if any, is not preserved. If the tree is already sealed (and not frozen),
    it is returned as is, without being copied.

    Parameters
    ----------
    tree : dict | list
        an :code:`easytree.dict`, an :code:`easytree.list`, or a builtin
        :code:`dict` or :code:`list`

    Returns
    -------
    sealed : dict | list

    Raises
    ------
    TypeError
        if the tree is not a list or a dict
    """
    if not isinstance(tree, (dict, list, builtins.dict, builtins.list)):
        raise TypeError(
            f"Expected tree to be instance of easytree.dict or easytree.list, received {type(tree).__name__}"
        )
    return cast(tree, sealed=True)


def unseal(
    tree: Union[builtins.dict, builtins.list]
) -> Union[dict, list]:
    """
    Returns an unsealed version of the tree

    The returned tree is neither sealed nor frozen. If the tree is already
    neither sealed nor frozen, it is returned as is, without being copied.

    Parameters
    ----------
    tree : dict | list
        an :code:`easytree.dict`, an :code:`easytree.list`, or a builtin
        :code:`dict` or :code:`list`

    Returns
    -------
    unsealed : dict | list

    Raises
    ------
    TypeError
        if the tree is not a list or a dict
    """
    if not isinstance(tree, (dict, list, builtins.dict, builtins.list)):
        raise TypeError(
            f"Expected tree to be instance of easytree.dict or easytree.list, received {type(tree).__name__}"
        )
    return cast(tree, sealed=False)
