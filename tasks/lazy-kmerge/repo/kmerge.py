def merge(*iterables, key=None, reverse=False, unique=False):
    """Lazily merge already-sorted iterables into one sorted iterator.

    - key works like sorted(key=...). With reverse=True the inputs are sorted in descending order
      and so is the output.
    - Ties: an item from an earlier iterable comes first; within one iterable, the original order.
    - unique=True drops an item whose key equals the key of the previously yielded item.
    - Must be lazy: nothing is consumed until the first item is requested, it works on infinite
      iterators, and it reads at most one item ahead from each input.
    """
    raise NotImplementedError
