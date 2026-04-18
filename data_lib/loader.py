import numpy as np
import pandas as pd


df = pd.read_csv("data/creditcard.csv")

# Map the original second-based time into Jan-Dec to mirror the target layout timeline.
df["Date"] = pd.Timestamp("2025-01-01") + pd.to_timedelta(
    (df["Time"] / df["Time"].max()) * 364, unit="D"
)
df["Date"] = df["Date"].dt.floor("D")


feature_options = [f"V{i}" for i in range(1, 29)]
default_feature = "V17"
min_date = df["Date"].min().date()
max_date = df["Date"].max().date()
amount_slider_max = int(max(200000, np.ceil(df["Amount"].max() / 1000) * 1000))
