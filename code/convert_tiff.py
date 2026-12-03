import argparse
from pathlib import Path

import numpy as np
import tifffile

def convert(source, destination, pattern="BGGR"):

    # Load original Bayer TIFF
    with tifffile.TiffFile(source) as tif:
        raw = tif.asarray()

    if raw.ndim != 2 or raw.dtype != np.uint16:
        raise ValueError(
            f"Expected single-channel uint16 TIFF: {source}"
        )

    height, width = raw.shape

    if height % 2 or width % 2:
        raise ValueError("Image dimensions must be even")

    if raw.max() > 4095:
        raise ValueError(
            "Pixel values exceed 12-bit range (4095)"
        )

    # Extract color channels from Bayer mosaic
    if pattern == "BGGR":

        blue = raw[0::2, 0::2]
        green1 = raw[0::2, 1::2]
        green2 = raw[1::2, 0::2]
        red = raw[1::2, 1::2]

    elif pattern == "RGGB":

        red = raw[0::2, 0::2]
        green1 = raw[0::2, 1::2]
        green2 = raw[1::2, 0::2]
        blue = raw[1::2, 1::2]

    else:
        raise ValueError("Unsupported Bayer pattern")

    # Scale 12-bit values to 16-bit
    scale = 65535.0 / 4095.0

    red = (red.astype(np.float64) * scale).astype(np.uint16)

    green = (
        (green1.astype(np.float64) +
         green2.astype(np.float64)) / 2.0 * scale
    ).astype(np.uint16)

    blue = (blue.astype(np.float64) * scale).astype(np.uint16)

    # GONet Wizard expects channel-first RGB
    rgb = np.stack([red, green, blue], axis=0)

    # Save TIFF
    destination.parent.mkdir(parents=True, exist_ok=True)

    tifffile.imwrite(
        destination,
        rgb,
        photometric="rgb",
        planarconfig="separate"
    )

    print(f"Converted: {source.name}")
    print(f"Saved to: {destination}")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "input",
        type=Path,
        help="Input TIFF file or directory"
    )

    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=None
    )

    parser.add_argument(
        "--pattern",
        choices=["BGGR", "RGGB"],
        default="BGGR"
    )

    args = parser.parse_args()

    source = args.input.expanduser()

    if source.is_file():

        destination = args.output or source.with_name(
            source.stem + ".tiff"
        )

        if destination.resolve() == source.resolve():
            parser.error("Cannot overwrite the original TIFF")

        convert(source, destination, args.pattern)

    elif source.is_dir():

        output_dir = args.output or (
            source / "converted"
        )

        files = sorted(
            p for p in source.iterdir()
            if p.suffix.lower() in [".tif", ".tiff"]
            and p.is_file()
        )

        for file in files:

            destination = output_dir / (
                file.stem + ".tiff"
            )

            if destination.resolve() == file.resolve():
                parser.error("Cannot overwrite the original TIFF")

            convert(file, destination, args.pattern)

        print(f"\nFinished converting {len(files)} files.")

    else:
        parser.error("Input path does not exist")


if __name__ == "__main__":
    main()