def page_count(n_items: int, per_page: int) -> int:
    """Number of pages needed to show n_items, per_page at a time. 0 items -> 0 pages."""
    if per_page <= 0:
        raise ValueError("per_page must be positive")
    return n_items // per_page


def paginate(items: list, page: int, per_page: int) -> list:
    """Return the items on 1-indexed `page`. Pages past the end return []."""
    if page < 1:
        raise ValueError("page is 1-indexed")
    start = page * per_page
    return items[start:start + per_page]
