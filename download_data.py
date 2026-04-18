"""
Download script for Kaggle Credit Card Fraud Detection dataset
Source: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud

Requirements:
    pip install requests

Usage:
    python download_data.py [--output data/]

The dataset will be downloaded from Kaggle's API endpoint and extracted
to the target directory. No Kaggle CLI authentication required.
"""

import os
import zipfile
import argparse
import requests


def download_dataset(output_dir="data"):
    url = "https://www.kaggle.com/api/v1/datasets/download/mlg-ulb/creditcardfraud"
    zip_path = os.path.join(output_dir, "creditcard.zip")
    csv_path = os.path.join(output_dir, "creditcard.csv")

    # Skip if already downloaded
    if os.path.exists(csv_path):
        print(f"Dataset already exists: {csv_path}")
        print(f"  Size: {os.path.getsize(csv_path) / 1e6:.1f} MB")
        return

    os.makedirs(output_dir, exist_ok=True)

    print("Downloading credit card fraud dataset from Kaggle...")
    print("  URL: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud")

    response = requests.get(url, stream=True, timeout=300)
    response.raise_for_status()
    total_size = int(response.headers.get("content-length", 0))

    downloaded = 0
    with open(zip_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
            downloaded += len(chunk)
            if total_size > 0:
                pct = (downloaded / total_size) * 100
                print(f"\r  Progress: {pct:.0f}% ({downloaded / 1e6:.1f} MB)", end="")

    print(f"\n  downloaded: {downloaded / 1e6:.1f} MB")

    print(f"Extracting to {output_dir}/ ...")
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(output_dir)

    os.remove(zip_path)  # clean up zip

    file_size = os.path.getsize(csv_path)
    print(f"  Dataset saved: {csv_path}")
    print(f"  Size: {file_size / 1e6:.1f} MB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download Kaggle credit card fraud dataset")
    parser.add_argument("--output", default="data", help="Directory to save the dataset")
    args = parser.parse_args()
    download_dataset(args.output)
