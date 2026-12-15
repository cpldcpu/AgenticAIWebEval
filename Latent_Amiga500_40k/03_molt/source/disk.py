"""Build the pre-DOS disk with the shared two-hunk loader checks."""
from pathlib import Path
import argparse
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--fast", action="store_true", help="test build in build/ only")
args = parser.parse_args()
subprocess.run(["node", "../tools/build.mjs", ".", "--raw-boot",
                "--fast" if args.fast else "--release"], cwd=root, check=True)
