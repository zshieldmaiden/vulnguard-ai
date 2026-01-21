"""
Script to download Kaggle vulnerability dataset.
Requires Kaggle API credentials: ~/.kaggle/kaggle.json

Download instructions:
1. Go to https://www.kaggle.com/settings/account
2. Click "Create New API Token" to download kaggle.json
3. Place kaggle.json in ~/.kaggle/
4. Run this script: python3 download_data.py
"""
import os
import subprocess
import sys


def download_kaggle_dataset():
    dataset_name = "francescomanzoni/vulnerability-management-datasets"
    output_dir = "data/raw"
    
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        cmd = f"kaggle datasets download -d {dataset_name} -p {output_dir} --unzip"
        print(f"Downloading {dataset_name}...")
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✓ Downloaded {dataset_name} to {output_dir}")
            # List downloaded files
            files = os.listdir(output_dir)
            print(f"Files: {files}")
            return True
        else:
            print(f"⚠ Download failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"⚠ Could not download from Kaggle: {e}")
        return False


def main():
    print("="*60)
    print("Kaggle Vulnerability Dataset Downloader")
    print("="*60)
    
    # Check for credentials
    kaggle_json = os.path.expanduser("~/.kaggle/kaggle.json")
    if not os.path.exists(kaggle_json):
        print("\n⚠ Kaggle credentials not found at ~/.kaggle/kaggle.json")
        print("\nSetup instructions:")
        print("1. Go to https://www.kaggle.com/settings/account")
        print("2. Click 'Create New API Token'")
        print("3. Place kaggle.json in ~/.kaggle/")
        print("4. Run: chmod 600 ~/.kaggle/kaggle.json")
        print("5. Try again")
        sys.exit(1)
    
    # Download
    success = download_kaggle_dataset()
    
    if success:
        print("\n✓ Download complete!")
        print("Next: Run: python3 -c \"import sys; sys.path.insert(0, '.'); from src.data_preprocessing import preprocess_vulnerability_data; preprocess_vulnerability_data('data/raw/cve.csv', 'data/raw/epss.csv', 'data/raw/kev.csv')\"")
    else:
        print("\n✗ Download failed. Check credentials or try manual download.")


if __name__ == "__main__":
    main()
