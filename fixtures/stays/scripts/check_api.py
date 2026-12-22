"""Check that the booking API token is set. The real call is left out here."""

import os
import sys

token = os.environ.get("BOOKING_API_TOKEN", "")
if not token:
    sys.exit("BOOKING_API_TOKEN is empty")
print(f"token found, {len(token)} characters")
