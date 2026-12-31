import hashlib
from pathlib import Path
from urllib.request import urlopen

URL = (
    "https://raw.githubusercontent.com/The-Strategy-Unit/pxtextmining/"
    "ba6c0a2f10ca9bb3b964b72afe6047b463095c75/datasets/v6framework_230831.csv"
)
SHA256 = "6c90cc740f2c486a17ef89be852f13f8ca434da4e2a06254a43288de7dc39567"
RAW = Path("data/raw/v6framework_230831.csv")

if __name__ == "__main__":
    data = urlopen(URL).read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise SystemExit("Checksum does not match: the file has changed.")
    RAW.parent.mkdir(parents=True, exist_ok=True)
    RAW.write_bytes(data)
    print(f"Saved {RAW}")