import argparse
from pathlib import Path
from PIL import Image, ImageEnhance

#individual image processing

def desaturate_image(input_path, output_path, reduction):
    factor = 1-(reduction/100)

    with Image.open(input_path) as original:

        image = original.convert("RGBA")
        alpha = image.getchannel("A")
        rgb = image.convert("RGB")
        result =ImageEnhance.Color(rgb).enhance(factor)

        result.putalpha(alpha)

        options = {}

        if original.info.get("icc_profile"):
            options["icc_profile"] = original.info["icc_profile"]

        output_path.parent.mkdir(parents=True, exist_ok=True) 
        result.save(output_path, format="PNG", **options)

# process directory

def batch_process(directory, reduction, recursive=False) :
    output_directory= directory/"desaturated" #whats this?

    files=directory.rglob("*") if recursive else directory.iterdir() 

    png_files=[
        file for file in files
        if file.is_file()
        and file.suffix.lower() == ".png"
        and file.stem.upper().endswith("DIF")
        and output_directory not in file.parents
    ]
    if not png_files:
        print("No PNGs ending in DIF found")
        return 0
    
    print(f"Found {len(png_files)} diffuse texture files")
    print(f"Saturation Reduced by {reduction}%")

    successful = 0
    failed = 0

    for index, file in enumerate(png_files, start=1):
        output_path = output_directory/file.relative_to(directory)

        try:
            desaturate_image(file, output_path, reduction)
            print(f"[{index}/{len(png_files)}] {file.name} - Ok")
            successful += 1

        except Exception as error:
            print (f"[Error] {file.name}: {error}")
            failed += 1

    print()
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Output folder:{output_directory}")

    return 1 if failed else 0



def main():

    parser = argparse.ArgumentParser(
        description="Batch reduce saturation of PNG images."
    )
        
    parser.add_argument(
        "directory",
        type=Path,
        help="Directory containing PNG images"
    )

    parser.add_argument(
        "reduction",
        type=float,
        help="Saturation reduction percentage (0-100)"
    )

    parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Include subdirectories"
    )

    args = parser.parse_args()

    if not args.directory.is_dir():
        parser.error("Specified directory does not exist.")

    if not 0 <= args.reduction <= 100:
        parser.error("Reduction must be between 0 and 100") 

    return batch_process(
        args.directory.resolve(),
        args.reduction,
        args.recursive
    )

if __name__ =="__main__":
    raise SystemExit(main())



