import sys
import os
from typing import List


def rooms(names: List[str] = []) -> int:
    return len(names) + len(os.sep) + len(sys.argv)
