import pandas as pd


def filter_df(df, start_date, end_date, amount_range, anomalous_only):
    dff = df.copy()
    dff = dff[(dff["Date"] >= pd.to_datetime(start_date)) & (dff["Date"] <= pd.to_datetime(end_date))]
    dff = dff[(dff["Amount"] >= amount_range[0]) & (dff["Amount"] <= amount_range[1])]
    if anomalous_only:
        dff = dff[dff["Class"] == 1]
    return dff
