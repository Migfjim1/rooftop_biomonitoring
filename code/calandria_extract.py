import tempfile
from pathlib import Path

import pandas as pd

from GONet_Wizard.commands.extract import (
    extract_counts_from_GONet,
)

def main():
    input_directory = Path("./tiffs/converted")
    input_files = sorted(input_directory.glob("*.tiff"))

    if not input_files:
        raise FileNotFoundError(f"No .tiff files found in {input_directory}")

    combined_output = input_directory / "combined.csv"
    first_chunk = True

    for input_file in input_files:
        print(f"Processing {input_file}")
        with tempfile.TemporaryDirectory() as temp_dir:
            for angle in range(-180, 180):
                angle_output = Path(temp_dir) / f"angle_{angle}.csv"
                extract_counts_from_GONet(
                    files=str(input_file),
                    red=True,
                    blue=True,
                    green=True,
                    shape="circle",
                    center="1044,760",
                    radius=760,
                    angles=f"{angle},{angle + 1}",
                    output=str(angle_output),
                    output_type="csv",
                )

                angle_data = pd.read_csv(angle_output)
                angle_data.to_csv(
                    combined_output,
                    mode="w" if first_chunk else "a",
                    index=False,
                    header=first_chunk,
                )
                first_chunk = False

            full_output = Path(temp_dir) / "angle_-180_180.csv"
            extract_counts_from_GONet(
                files=str(input_file),
                red=True,
                blue=True,
                green=True,
                shape="circle",
                center="1044,760",
                radius=760,
                angles="-180,180",
                output=str(full_output),
                output_type="csv",
            )

            full_data = pd.read_csv(full_output)
            full_data.to_csv(
                combined_output,
                mode="a",
                index=False,
                header=False,
            )

    print(f"Combined results saved to {combined_output}")


if __name__ == "__main__":
    main()
