import argparse
from datetime import datetime
from pathlib import Path
from PIL import Image, ExifTags

VALID_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.gif', '.bmp')

def print_error(error_msg: str):
    print(f"[❌] {error_msg}")

def print_success(success_msg: str):
    print(f"[✅] {success_msg}")

def show_metadata(img_path: Path):
    with Image.open(img_path) as img:
        print(f"Format:         {img.format}")
        print(f"Dimension:      {img.width}x{img.height}")
        print(f"Mode:           {img.mode}")

        for key, value in img.info.items():
            if isinstance(value, (bytes, dict)):
                continue
            print(f"{key}: {value}")
        try:
            exif = img.getexif()
        except Exception:
            exif = {}
        for tag_id, value in exif.items():
            print(f"{ExifTags.TAGS.get(tag_id, tag_id)}: {value}")


def format_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024**2:
        return f"{size / 1024:.2f} KB"
    return f"{size / 1024**2:.2f} MB" # / 1024**2:.2f transform in MegaBytes and get two decimals

def show_file_info(img_path: Path):
    img_stat = img_path.stat()
    print(f"====== {img_path.name} ======")
    print(f"Size:           {format_size(img_stat.st_size)}") 
    if hasattr(img_stat, "st_birthtime"):
        label = "Created"
        created = img_stat.st_birthtime
    else:
        label = "Changed"
        created = img_stat.st_ctime
    print(f"{label + ':':<16}{datetime.fromtimestamp(created).strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"Modified:       {datetime.fromtimestamp(img_stat.st_mtime).strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"Accessed:       {datetime.fromtimestamp(img_stat.st_atime).strftime('%d/%m/%Y %H:%M:%S')}")

def is_valid_image(path: Path) -> bool:
    if not path.is_file():
        print_error(f"file doesn't exist or is not a file {path}")
        return False
    if path.suffix.lower() not in VALID_EXTENSIONS:
        print_error(f"Invalid suffix {path}")
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description="EXIF and metadata extractor")
    parser.add_argument("files", nargs="+", help="Images for analizing")
    # nargs="+" expect one or more arguments, 1 es obligatory, "*" expects none or more and "?" expect 0 or 1
    args = parser.parse_args()

    for f in args.files:
        img_path = Path(f)
        if not is_valid_image(img_path):
            continue
        print_success(f"OK: {img_path.name}")
        show_file_info(img_path)
        show_metadata(img_path)


if __name__ == "__main__":
    main()