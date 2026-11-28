def parse_line(line: str) -> list[str]:
    """Split one CSV line into fields."""
    return line.split(",")
