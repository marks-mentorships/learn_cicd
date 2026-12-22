"""Write the raw CSV files of the stays repo and the three broken copies. Same seed, same files.

Run from the course root: python fixtures/make_data.py
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
SEEDS = Path("warehouse") / "seeds"
CITIES = ["Hanoi", "Hoi An", "Da Nang", "Sa Pa"]
START = date(2020, 1, 1)


def pick(rng, options):
    # only random() has a stable sequence across Python versions
    return options[int(rng.random() * len(options))]


def write(repo, name, header, rows):
    path = HERE / repo / SEEDS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def main():
    rng = random.Random(44)

    users = [
        (i, f"guest{i:02d}@example.com", START - timedelta(days=int(rng.random() * 200)))
        for i in range(1, 61)
    ]

    listings = []
    for i in range(1, 25):
        city = CITIES[i % 4]
        price = 10 + int(rng.random() * 80) * 0.5
        listings.append([i, f"Homestay {i:02d}", city, f"{price:.1f}"])
    listings[3][2] = "Hanio"  # listing 4: the typo from the city sheet
    listings[1][3] = "12,5"  # listing 2: a decimal comma

    bookings = []
    for i in range(1, 401):
        created = START + timedelta(days=(i - 1) * 90 // 400)
        user, listing = 1 + int(rng.random() * 60), 1 + int(rng.random() * 24)
        check_in = created + timedelta(days=1 + int(rng.random() * 30))
        check_out = check_in + timedelta(days=1 + int(rng.random() * 6))
        status = pick(rng, ["paid"] * 7 + ["pending"] * 2 + ["cancelled"])
        if i == 44:
            user, listing, created, status = 5, 2, date(2020, 1, 4), "paid"
        bookings.append((i, user, listing, check_in, check_out, status, created))

    listing_columns = ["id", "name", "city", "price_per_night"]
    booking_columns = [
        "id", "user_id", "listing_id", "check_in", "check_out", "status", "created_at",
    ]
    write("stays", "raw_users.csv", ["id", "email", "created_at"], users)
    write("stays", "raw_listings.csv", listing_columns, listings)
    write("stays", "raw_bookings.csv", booking_columns, bookings)

    bad_city = [row[:2] + ["Sapa Town"] + row[3:] if row[0] == 7 else row for row in listings]
    write("variants/bad_city", "raw_listings.csv", listing_columns, bad_city)
    booking_44 = bookings[43]
    write("variants/duplicate_booking", "raw_bookings.csv", booking_columns, [*bookings, booking_44])
    orphan = [row[:2] + (99,) + row[3:] if row[0] == 44 else row for row in bookings]
    write("variants/orphan_booking", "raw_bookings.csv", booking_columns, orphan)


if __name__ == "__main__":
    main()
