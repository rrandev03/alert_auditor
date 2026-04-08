"""Cofire function finds the number of times that each pair of alerts co-fired, or fired within 10 minutes of the other."""

import pandas as pd

def cofire(df):
    cofires = []
    df["fire_time"] = pd.to_datetime(df["fire_time"])
    for idx, row in df.iterrows():
        window = df.loc[
            (
                df["fire_time"].between(
                    row["fire_time"] - pd.Timedelta(minutes=10),
                    row["fire_time"] + pd.Timedelta(minutes=10),
                )
            )
            & (df["affected_service"] != row["affected_service"])
        ]
        for idx, window_row in window.iterrows():
            cofires.append((row["affected_service"], window_row["affected_service"]))
    cofire_counts = pd.Series(cofires).value_counts()
    # print(cofire_counts)
    return cofire_counts
