"""Build a local HTML and aggregate CSV report from an explicit JSON configuration."""
import argparse
import json
from pathlib import Path

from . import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True, type=Path)
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding='utf8'))
    result = run(config)
    print(f"{result['rows']:,} rows · {len(result['features'])} features")
    print(config['output'], config['summary_csv'], sep='\n')


if __name__ == '__main__':
    main()
