"""Read DBG! probes or a four-word frame meter in LatentCap memory dumps."""
import argparse
from pathlib import Path
import struct


def read_block(prefix, frame, marker, count):
    for bank in ("slow", "chip"):
        path = Path(f"{prefix}_d{frame:05d}_{bank}.bin")
        if not path.exists():
            continue
        data = path.read_bytes()
        offset = data.find(marker)
        if offset >= 0 and offset + len(marker) + 2 * count <= len(data):
            return bank, struct.unpack_from(f">{count}H", data, offset + len(marker))
    raise ValueError(f"no {marker!r} block found")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix")
    parser.add_argument("frames", nargs="+", type=int)
    parser.add_argument("--meter", help="ASCII marker before submitted, overruns, last frame, last overrun")
    parser.add_argument("--expect", type=int, help="require a complete, zero-overrun meter at the final dump")
    args = parser.parse_args()
    if args.expect is not None and (not args.meter or not 1 <= args.expect <= 65535):
        parser.error("--expect requires --meter and a count from 1 to 65535")
    if args.meter is not None and (not args.meter or not args.meter.isascii()):
        parser.error("use a non-empty ASCII meter marker")
    failed = False
    for index, frame in enumerate(args.frames):
        try:
            if args.meter:
                bank, values = read_block(args.prefix, frame, args.meter.encode(), 4)
                draws, misses, last, late = values
                print(f"frame {frame} ({bank}): submitted {draws}, overruns {misses}, "
                      f"last frame {last}, last overrun {late}")
                if args.expect and index == len(args.frames) - 1:
                    if values != (args.expect, 0, args.expect - 1, 0):
                        print(f"expected {args.expect} completed frames with zero overruns")
                        failed = True
            else:
                bank, w = read_block(args.prefix, frame, b"DBG!", 14)
                print(f"frame {frame} ({bank}): stage {w[0]} synth {w[1]} "
                      f"part end lines {list(w[2:10])} probes {list(w[10:14])}")
        except ValueError as error:
            print(f"frame {frame}: {error}")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
