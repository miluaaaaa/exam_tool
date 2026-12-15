#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from cloze_variant_builder import *
from cloze_variant_cli import *
from cloze_variant_rules import *


if __name__ == "__main__":
    raise SystemExit(main())
