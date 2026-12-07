"""Expanded live AMNESTY authorization predicate, exhaustive Boolean model."""
from itertools import product
def invoke(candidate, grant, token, key):
    return candidate and grant and token and key
def main():
    for candidate, grant, token, key in product((False, True), repeat=4):
        allowed = invoke(candidate, grant, token, key)
        assert allowed == all((candidate, grant, token, key))
        if not key:
            assert not allowed
    for valid_sig in (False, True):
        assert not invoke(valid_sig, False, False, False)
    print("PASS: 16 assignments; explicit declarant key binding required")
if __name__ == "__main__":
    main()
