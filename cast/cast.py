#!/usr/bin/env python3
"""Small executable entrypoint for OpenCastKits (OCK)."""
import sys

from ock.application import main


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        from ock.config import validate_config
        from ock.providers.registry import DEFAULT_CONFIG
        validate_config(DEFAULT_CONFIG)
        print("selftest ok")
    else:
        main()
