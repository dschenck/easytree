# easytree
[![pythons](https://img.shields.io/badge/python-3.8%20%7C%203.9%20%7C%203.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)](https://pypi.org/project/easytree)
[![tests and coverage](https://github.com/dschenck/easytree/actions/workflows/testing.yml/badge.svg?branch=main)](https://github.com/dschenck/easytree/actions/workflows/testing.yml)
[![PyPI version](https://badge.fury.io/py/easytree.svg)](https://badge.fury.io/py/easytree) 
[![Documentation Status](https://readthedocs.org/projects/easytree/badge/?version=latest)](https://easytree.readthedocs.io/en/latest/?badge=latest) 
[![Code style: ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/format.json)](https://github.com/astral-sh/ruff)
[![Coverage](https://codecov.io/gh/dschenck/easytree/branch/main/graph/badge.svg?token=CPJXDL17CB )](https://codecov.io/gh/dschenck/easytree)

A recursive dot-styled defaultdict to read and write deeply-nested trees

## Documentation
Documentation is hosted on [read the docs](https://easytree.readthedocs.io/en/latest/)

## Installation
```
pip install easytree
```
or, with [uv](https://docs.astral.sh/uv/)
```
uv add easytree
```

## Quickstart 
The outputs below are pretty-printed for readability.
```python
>>> import easytree

>>> tree = easytree.dict()
>>> tree.foo.bar.baz = "Hello world!"
>>> tree 
{
    "foo": {
        "bar": {
            "baz": "Hello world!"
        }
    }
}
```

Creating trees that combine both list and dict nodes is easy
```python
>>> friends = easytree.list()
>>> friends.append({"firstname":"Alice"})
{"firstname": "Alice"}
>>> friends[0].address.country = "Netherlands"
>>> friends[0]["interests"].append("science")
"science"
>>> friends
[
    {
        "firstname": "Alice",
        "address": {
            "country": "Netherlands"
        },
        "interests": [
            "science"
        ]
    }
]
```

Writing deeply-nested trees with list nodes is easy with a context-manager:
```python
>>> profile = easytree.dict()
>>> with profile.friends.append({"firstname":"Flora"}) as friend: 
...     friend.birthday = "25/02"
...     friend.address.country = "France"
>>> profile
{
    "friends": [
        {
            "firstname": "Flora",
            "birthday": "25/02",
            "address": {
                "country": "France"
            }
        }
    ]
}
```

## Sealing and freezing
Reading a missing key on an `easytree.dict` never raises an error, which makes typos easy to miss. 
*Sealing* a tree prevents new nodes from being created (existing values can still be edited), and *freezing* a tree makes it read-only.
```python
>>> person = easytree.dict({"name":"Bob", "address":{"city":"New York"}}, sealed=True)
>>> person.name = "Alice"   # editing an existing value is allowed
>>> person.adress.city      # typo
Traceback (most recent call last):
  ...
AttributeError: sealed easytree.dict has no attribute 'adress'

>>> person = easytree.freeze(person)
>>> person.address.city = "Los Angeles"
Traceback (most recent call last):
  ...
AttributeError: cannot set attribute 'city' on frozen easytree.dict
```
Use `easytree.seal`, `easytree.unseal`, `easytree.freeze` and `easytree.unfreeze` to return a sealed, unsealed, frozen or unfrozen version of a tree, and `easytree.sealed` and `easytree.frozen` to check its state. 
See the [documentation](https://easytree.readthedocs.io/en/latest/contents/sealing-freezing.html) for details.

## Subclassing
You can subclass `easytree.dict` and `easytree.list` to add your own methods. If you override `__init__`, keep its signature unchanged (`sealed` and `frozen` included).
```python
>>> class Person(easytree.dict):
...     def greet(self):
...         return f"Hello, my name is {self.firstname}"

>>> Person(firstname="Sally").greet()
'Hello, my name is Sally'
```
See the [documentation](https://easytree.readthedocs.io/en/latest/contents/subclassing.html) for a complete example.

## Contributing
See the [contributing guide](https://easytree.readthedocs.io/en/latest/contents/contributing.html) for how to set up the project, run the checks and release.
