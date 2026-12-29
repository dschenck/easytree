# Temporary file to check that a failing CI check blocks the merge. Do not merge.
def test_scratch():
    x = {  'a':1,'b':   2 }
    assert x['a'] == 1
