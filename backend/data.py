
import os
import requests
import pandas as pd

DATA_URL = "https://catalog.ourworldindata.org/energy/owid_energy/owid_energy.csv"

DATA_DIR = "data"
DATA_FILE = os.path.join(DATA_DIR, "owid_energy.csv")
TEMP_FILE = DATA_FILE + ".tmp"


def download_dataset():
    os.makedirs(DATA_DIR, exist_ok=True)

    try:
        print("Connecting to Our World in Data...")

        response = requests.get(
            DATA_URL,
            timeout=(10, 60),
            stream=True
        )

        response.raise_for_status()

        with open(TEMP_FILE, "wb") as file:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    file.write(chunk)

        # Validate the downloaded CSV
        df = pd.read_csv(TEMP_FILE, nrows=5)

        if df.empty or len(df.columns) == 0:
            raise ValueError("Downloaded dataset is invalid.")

        os.replace(TEMP_FILE, DATA_FILE)

        print("Dataset downloaded successfully!")
        print(f"Columns available: {len(df.columns)}")

    except Exception as error:

        if os.path.exists(TEMP_FILE):
            os.remove(TEMP_FILE)

        print(f"Download failed: {error}")

        if os.path.exists(DATA_FILE):
            print("Using previously downloaded dataset.")
        else:
            print("No cached dataset is available.")
            raise


if __name__ == "__main__":
    download_dataset()
