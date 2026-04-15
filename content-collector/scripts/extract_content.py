#!/usr/bin/env python3
"""Detect the platform for a URL and print the extraction route."""

from __future__ import annotations

import argparse

from collector_common import print_json
from collector_extractors import detect_platform


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect which extraction strategy to use for a URL.")
    parser.add_argument("url", help="The URL to inspect.")
    args = parser.parse_args()
    print_json(detect_platform(args.url))


if __name__ == "__main__":
    main()
