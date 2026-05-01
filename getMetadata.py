import os
import re
from PIL import Image
from PIL.ExifTags import TAGS
import pandas as pd

PHOTO_LIBRARY_PATH = r"" # Update this path
OUTPUT_CSV = r"" # Update this path

EXCLUDE_TAGS = {'MakerNote', 'UserComment', 'ComponentsConfiguration'}

# Sanitize value by removing non-printable characters
def clean_value(value):
    try:
        if isinstance(value, bytes):
            value = value.decode(errors="ignore")
        value = str(value)
        return re.sub(r'[^\x20-\x7E]', '', value)  # remove non-printable ASCII
    except Exception:
        return ""

# Extract EXIF metadata from an image file
def extract_exif_data(image_path):
    data = {
        "FilePath": image_path,
        "FileName": os.path.basename(image_path)
    }

    try:
        with Image.open(image_path) as img:
            exif_data = img._getexif()
            if not exif_data:
                return data

            for tag_id, value in exif_data.items():
                tag = TAGS.get(tag_id, tag_id)
                if tag in EXCLUDE_TAGS:
                    continue
                data[tag] = clean_value(value)

            # Add image dimensions
            data["Width"], data["Height"] = img.size
    except Exception as e:
        print(f"Error reading {image_path}: {e}")
    
    return data

# Recursively find JPEG files
def get_jpeg_files(root_path):
    jpeg_files = []
    for root, _, files in os.walk(root_path):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg')):
                jpeg_files.append(os.path.join(root, file))
    return jpeg_files

# Run the extraction
def main():
    files = get_jpeg_files(PHOTO_LIBRARY_PATH)
    print(f"Found {len(files)} JPEGs.")

    metadata_list = []
    for f in files:
        metadata = extract_exif_data(f)
        metadata_list.append(metadata)

    df = pd.DataFrame(metadata_list)
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"Saved metadata to {OUTPUT_CSV}")

if __name__ == "__main__":
    main()