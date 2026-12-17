"""Command line entry point for Receipt Reader."""

import argparse
import json
import sys
from pathlib import Path

from .fields import parse_fields
from .file_io import IMAGE_TYPES, encode_file, list_files
from .gpt import extract_receipt_info

# Simulated model replies exercise the exact same parser as online extraction.
DEMO = {
    "sample-cafe.jpg": '{"date":"2026-10-02","vendor":"Sample Cafe","amount":"AED 28.50","category":"Meals"}',
    "faded.png": '{"date":null,"vendor":"Example Stationery","amount":"1?5.00","category":"Office Supplies"}',
}


def process_directory(dirpath, *, client=None):
    images = list(list_files(dirpath))
    if not images:
        raise ValueError("No eligible JPEG or PNG images found")
    if client is None:
        from openai import OpenAI

        client = OpenAI()
    results = {}
    for name, path in images:
        media = IMAGE_TYPES[Path(name).suffix.lower()]
        try:
            results[name] = extract_receipt_info(
                encode_file(path), media, client=client
            )
        except ValueError:
            results[name] = {
                "error": "Could not read a valid receipt response. Review this file."
            }
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "dirpath", nargs="?", help="folder containing only receipts you intend to send"
    )
    parser.add_argument(
        "--demo", action="store_true", help="run offline on simulated model replies"
    )
    parser.add_argument(
        "--send",
        action="store_true",
        help="send eligible receipt images to the OpenAI API",
    )
    parser.add_argument(
        "--print", action="store_true", help=argparse.SUPPRESS
    )  # Old output flag.
    args = parser.parse_args(argv)
    if args.demo and not (args.dirpath or args.send):
        results = {name: parse_fields(text) for name, text in DEMO.items()}
    elif args.dirpath and args.send and not args.demo:
        try:
            from openai import OpenAIError
        except ImportError:
            parser.error(
                "Install the dependencies in requirements.txt before using --send."
            )
        try:
            results = process_directory(args.dirpath)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        except OpenAIError:
            # Provider errors may contain private receipt information.
            parser.error(
                "API request failed. Check your key, connection, limits and image format."
            )
    else:
        parser.error(
            "Use --demo to run locally, or --send FOLDER to send images to the OpenAI API."
        )
    print(json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False))
    return int(any("error" in row for row in results.values()))


if __name__ == "__main__":
    sys.exit(main())
