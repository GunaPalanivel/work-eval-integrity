import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from finetune.packing import build_report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--block-size", type=int, default=36)
    args = parser.parse_args()
    build_report(args.data, args.output, args.block_size)


if __name__ == "__main__":
    main()
