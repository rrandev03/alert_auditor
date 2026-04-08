"""Fast_fire function finds the percentage of alerts for each alert + service combination that resolved within 10 minutes (indicating a high 'flap rate')."""

import pandas as pd

def fast_fire(df):
    # df = pd.read_csv(csv_path)
    df["resolution_time"] = (
        pd.to_datetime(df["resolved_time"]) - pd.to_datetime(df["fire_time"])
    ).dt.total_seconds() / 60
    filtered = df.loc[df["resolution_time"] < 10]
    # print(filtered)
    filtered_fire_counts = (
        filtered.groupby(by=["alert_name", "affected_service"])
        .agg(flap_fire_count=("fire_time", "count"))
        .reset_index()
    )
    full_fire_counts = (
        df.groupby(by=["alert_name", "affected_service"])
        .agg(total_fire_count=("fire_time", "count"))
        .reset_index()
    )
    merged = pd.merge(
        filtered_fire_counts,
        full_fire_counts,
        on=["alert_name", "affected_service"],
        how="outer",
    )
    merged["flap_rate"] = (
        merged["flap_fire_count"] / merged["total_fire_count"] * 100
    ).fillna(0)
    return merged
