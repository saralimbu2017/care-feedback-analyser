from hashlib import sha256


def is_test(respondent: str) -> bool:
    return int(sha256(f"care-v1:{respondent}".encode()).hexdigest(), 16) % 100 < 20


def split(df):
    mask = df["respondent"].astype(str).map(is_test)
    return df[~mask].reset_index(drop=True), df[mask].reset_index(drop=True)
