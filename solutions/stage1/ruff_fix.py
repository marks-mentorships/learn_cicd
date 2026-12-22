"""Revenue helpers."""


def average_price(prices: list[float | None]) -> float:
    """Average the prices, skipping missing ones."""
    known = [p for p in prices if p is not None]
    if len(known) == 0:
        return 0.0
    return sum(known) / len(known)


def add_booking(booking_id: int, bookings: list[int] | None = None) -> list[int]:
    """Add one id to a list. Without a list, start a new one."""
    if bookings is None:
        bookings = []
    bookings.append(booking_id)
    return bookings
