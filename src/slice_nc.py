from pathlib import Path

import xarray as xr


def slice_nc(
    input_file: Path,
    output_file: Path,
) -> None:
    """Convert an iMOD IDF raster to ESRI ASCII format."""

    # Read IDF
    data = xr.open_dataarray(input_file)

    data = data.isel(time=0)

    data.to_netcdf(output_file)


def main() -> None:
    input_file = Path(
        r"p:\doorontwikkeling-dpzw-effectmodule\Landbouw\Data\Archive\Invoer\REF2017BP18\ActYld.nc"
    )

    output_file = input_file.with_stem(input_file.stem + "_sliced")

    slice_nc(
        input_file=input_file,
        output_file=output_file,
    )

    print(f"Created: {output_file}")


if __name__ == "__main__":
    main()
