"""Count occupied positions in lossless LatentCapST captures, not in the PRG."""
from pathlib import Path
import argparse
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('prefix', type=Path, help='path passed to LatentCapST --out')
parser.add_argument('--first', type=int, default=87)
args = parser.parse_args()
previous = None
smallest = 32768
for i in range(args.first, args.first + 5120):
    with Image.open(f'{args.prefix}_f{i:05d}.png') as image:
        rgb = image.convert('RGB')
    paper = rgb.getpixel((0,0))
    counts = [n for n, colour in rgb.getcolors(4) if colour != paper]
    if len(counts) != 2 or sum(counts) != 32768:
        raise ValueError(f'frame {i}: {counts}')
    smallest = min(smallest, *counts)
    current = rgb.tobytes()
    if current == previous:
        raise ValueError(f'repeated frame {i}')
    previous = current
print(f'5120 changing pictures with 32768 occupied positions. Smallest ink count {smallest}.')
