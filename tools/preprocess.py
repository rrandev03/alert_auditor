"""Calculates basic statistics from the alerts data, such as total number of alerts, average resolution time, most common response, and most common responder for each alert + service combo."""

import pandas as pd


def stats(df):
    df["resolution_time"] = (
        pd.to_datetime(df["resolved_time"]) - pd.to_datetime(df["fire_time"])
    ).dt.total_seconds() / 60
    return (
        df.groupby(["alert_name", "affected_service"])
        .agg(
            fire_count=("fire_time", "count"),
            avg_resolution_time=("resolution_time", "mean"),
            most_common_action=("action_taken", lambda x: x.mode()[0]),
            most_common_responder=("responder", lambda x: x.mode()[0]),
        )
        .reset_index()
    )


# print(stats("sample_data.csv"))
