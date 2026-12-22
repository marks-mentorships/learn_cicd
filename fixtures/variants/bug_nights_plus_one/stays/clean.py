"""Clean raw values from the booking app and the city sheet."""

from datetime import date

CITY_FIXES = {"hanio": "Hanoi", "ha noi": "Hanoi", "danang": "Da Nang"}


def clean_city(raw: str) -> str:
    """Trim a city name and fix the known typos."""
    name = " ".join(raw.split())
    return CITY_FIXES.get(name.lower(), name.title())


def parse_price(raw: str) -> float:
    """Turn a price such as "12.5" or "12,5" into a number."""
    price = float(raw.strip().replace(",", "."))
    if price < 0:
        raise ValueError(f"price cannot be negative: {raw}")
    return price


def count_nights(check_in: date, check_out: date) -> int:
    """Count the nights between two dates. Check-out must be later."""
    nights = (check_out - check_in).days + 1
    if nights < 1:
        raise ValueError("check_out must be after check_in")
    return nights
