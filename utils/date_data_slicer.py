import pandas as pd

def load_and_slice_dataset(
    dataset_path: str,
    analysis_date: str,
    date_col: str,
    text_cols: list
):
    df = pd.read_csv(dataset_path)

    df[date_col] = pd.to_datetime(
    df[date_col],
    dayfirst=True,
    errors="coerce"
)
    analysis_date = pd.to_datetime(analysis_date)

    df = df[df[date_col] <= analysis_date]

    df["text"] = ""
    for col in text_cols:
        if col in df.columns:
            df["text"] += df[col].astype(str) + " "

    df = df.dropna(subset=[date_col, "text"])
    df["text"] = df["text"].str.strip()
    df = df[df["text"].str.len() > 30]

    df = df.reset_index(drop=True)

    return df[[date_col, "text"]]
