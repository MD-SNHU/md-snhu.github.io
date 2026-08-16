"""Small data helper. This is shared by app startup and the callbacks."""

import pandas as pd


def records_to_dataframe(records: list) -> pd.DataFrame:
    """Turn MongoDB records into a DataFrame for the table.

    Safe to call with an empty list, which just gives back an empty
    DataFrame instead of crashing like the old version did.
    """
    df = pd.DataFrame.from_records(records)
    # ENHANCEMENT: drop _id if it's there.
    # The old original version dropped it in two places.
    if "_id" in df.columns:
        df = df.drop(columns=["_id"])
    return df