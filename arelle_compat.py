# arelle_compat.py  – import once, as early as possible
import collections, sys

if sys.version_info >= (3, 10):
    import collections.abc as cabc
    for name in ("MutableSet", "MutableMapping", "Mapping",
                 "Sequence", "MutableSequence"):
        if not hasattr(collections, name):
            setattr(collections, name, getattr(cabc, name))
