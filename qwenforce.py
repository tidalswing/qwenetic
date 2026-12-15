#!/usr/bin/env python3
"""Compatibility entry point. Prefer qwenetic.py."""
if __name__ == "__main__":
    import runpy
    runpy.run_module("qwenetic", run_name="__main__")
