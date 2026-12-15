"""Run the brand tools: python -m tools.kn sync|check."""

import sys

from .sync import main

sys.exit(main())
