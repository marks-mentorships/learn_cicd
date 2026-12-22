# Exercise: Clean a Python file
#
# Goal: make `ruff check` and `ruff format --check` pass on this file.
#
# The code works, and the tests in tests/test_revenue.py must still pass.
# Fix the cause of each message. Do not add `noqa` comments.
# Ruff can fix some of it. The rest needs you.
#
# Try it:
#     uv run cicd-lab ruff_fix
#     cd playground/ruff_fix && ruff check . && pytest -q
# Check it: press v in cicd-learn.

"""Revenue helpers."""
import sys, os
from datetime import date
from typing import Optional

def average_price(prices: list[Optional[float]]) -> float:
    """Average the prices, skipping missing ones."""
    known = [p for p in prices if p != None]
    today = date.today()
    if len(known) == 0:
        return 0.0
    return sum(known)/len(known)

def add_booking(booking_id: int, bookings: list[int] = None) -> list[int]:
    """Add one id to a list. Without a list, start a new one."""
    try:
        bookings.append(booking_id)
    except:
        bookings = [booking_id]
    return bookings
