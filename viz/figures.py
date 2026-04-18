import math
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import MinMaxScaler

from config.palette import PALETTE
from viz.layouts import base_layout

OVERLAY_COLORS = [
    "#3b93e6", "#ff4d53", "#3fca7a", "#f5c842",
    "#e040fb", "#00e5ff", "#ff6e40", "#69f0ae",
]


def _anomaly_risk_colors(scores):
    """Map anomaly scores to risk colors: green → yellow → orange → red."""
    scores = np.asarray(scores)
    if len(scores) == 0:
        return [], [], []
    low = np.percentile(scores, 25)
    high = np.percentile(scores, 75)
    colors, r_labels, r_values = [], [], []
    for s in scores:
        if high <= low:
            colors.append(PALETTE["green"])
            r_labels.append("Low Risk")
        elif s <= low:
            colors.append(PALETTE["green"])
            r_labels.append("Low Risk")
        elif s <= (low + high) / 2:
            colors.append(PALETTE["yellow"])
            r_labels.append("Mild Risk")
        elif s <= high:
            colors.append(PALETTE["orange"])
            r_labels.append("Medium Risk")
        else:
            colors.append(PALETTE["red"])
            r_labels.append("High Risk")
        if s <= low:
            r_values.append(0)
        elif s <= (low + high) / 2:
            r_values.append(1)
        elif s <= high:
            r_values.append(2)
        else:
            r_values.append(3)
    return colors, r_labels, np.array(r_values)


def make_anomalies_time(fraud, start_date, end_date):
    days = pd.date_range(pd.to_datetime(start_date), pd.to_datetime(end_date), freq="D")
    anom_daily = (
        fraud.groupby(pd.Grouper(key="Date", freq="D")).size().reindex(days, fill_value=0)
        if len(days) else pd.Series(dtype="int64")
    )
    fig = go.Figure(
        go.Scatter(
            x=anom_daily.index, y=anom_daily.values, mode="lines",
            line={"color": PALETTE["red"], "width": 2},
            fill="tozeroy", fillcolor="rgba(255,77,83,0.17)", name="Anomalies",
            text=[f"Date: {d.strftime('%Y-%m-%d')}<br>Cases: {int(v)}"
                  for d, v in zip(anom_daily.index, anom_daily.values)],
            hovertemplate="%{text}<extra>%{fullData.name}</extra>",
        )
    )
    fig.update_xaxes(tickformat="%b %d")
    if len(anom_daily) > 0 and anom_daily.max() > 0:
        fig.update_yaxes(range=[0, anom_daily.max() * 1.15])
    return base_layout(fig, "Anomalies Over Time", "Date", "Count")


def make_class_dist(normal_count, total_anom):
    class_values = [normal_count, total_anom]
    class_labels = ["Normal", "Anomalous"]
    fig = go.Figure(
        go.Bar(
            x=class_labels, y=class_values,
            text=[f"{v:,}" for v in class_values],
            textposition="outside",
            marker_color=[PALETTE["blue"], PALETTE["red"]], name="Class",
        )
    )
    fig = base_layout(fig, "Normal vs Anomalous Distribution", None, "Count")
    fig.update_yaxes(range=[0, max(class_values) * 1.2])
    return fig


def make_amount_dist(normal):
    p99 = normal["Amount"].quantile(0.99) if len(normal) > 10 else normal["Amount"].max()
    fig = go.Figure(
        go.Histogram(
            x=normal["Amount"], nbinsx=24, name="Normal",
            marker_color=PALETTE["blue"], opacity=0.9,
            hovertemplate="%{y} transactions<extra></extra>",
        )
    )
    fig.update_xaxes(range=[0, p99 * 1.1 if p99 > 0 else 1000])
    fig.update_yaxes(range=[0, max(1, len(normal))])
    return base_layout(fig, "Transaction Amount Distribution", "Amount", "Frequency")


def make_anom_amount_dist(fraud):
    fraud_p95 = fraud["Amount"].quantile(0.95) if len(fraud) > 10 else fraud["Amount"].max()
    fig = go.Figure(
        go.Histogram(
            x=fraud["Amount"], nbinsx=16, name="Anomalous",
            marker_color=PALETTE["red"], opacity=0.95,
            hovertemplate="%{y} transactions<extra></extra>",
        )
    )
    fig.update_xaxes(range=[0, fraud_p95 * 1.2 if fraud_p95 > 0 else 1000])
    fig.update_yaxes(range=[0, max(1, len(fraud))])
    return base_layout(fig, "Anomalous Amount Distribution", "Amount", "Frequency")


def make_risk_matrix(dff, normal, global_normal_df):
    # Create a stacked bar chart showing, for each model version,
    # the count of transactions predicted as normal vs anomalous.
    # X-axis: Model versions (v1.0 to v3.0)
    # Y-axis: Count of transactions
    # Bottom stack (blue): Predicted normal count (score < threshold)
    # Top stack (red): Predicted anomalous count (score >= threshold)
    
    if len(dff) == 0:
        fig = go.Figure()
        return base_layout(fig, "Anomaly Risk Matrix", "Version", "Count")
    
    # Define model versions and their thresholds
    # Thresholds represent the minimum anomaly score to be considered anomalous
    VERSIONS = {
        "v1.0": 0.30,
        "v1.1": 0.35,
        "v1.2": 0.40,
        "v2.0": 0.45,
        "v2.1": 0.50,
        "v2.2": 0.55,
        "v3.0": 0.60,
    }
    version_names = list(VERSIONS.keys())
    thresholds = list(VERSIONS.values())
    
    # Features for anomaly score: V1-V28 + Amount
    feature_cols = [f"V{i}" for i in range(1, 29)] + ["Amount"]
    X = dff[feature_cols].values
    
    # Train Isolation Forest on normal data to avoid leakage
    if len(global_normal_df) > 0:
        X_train = global_normal_df[feature_cols].values
    else:
        # Fallback to normal data in the filtered set
        X_train = normal[feature_cols].values if len(normal) > 0 else X
    
    iso = IsolationForest(n_estimators=200, random_state=42)
    iso.fit(X_train)
    
    # Decision function: more negative = more anomalous -> convert to anomaly score [0,1]
    raw_scores = iso.decision_function(X)
    # Invert so that higher score means more anomalous
    scores = -raw_scores
    # Normalize to [0,1]
    if scores.max() - scores.min() > 0:
        scores = (scores - scores.min()) / (scores.max() - scores.min())
    else:
        scores = np.zeros_like(scores)
    
    # Calculate counts for each version
    pred_normal_counts = []   # predicted as normal (score < threshold)
    pred_anomaly_counts = []  # predicted as anomalous (score >= threshold)
    
    for threshold in thresholds:
        pred_anomaly_mask = (scores >= threshold)  # boolean array
        pred_anomaly_count = pred_anomaly_mask.sum()  # sum of True values
        pred_normal_count = len(scores) - pred_anomaly_count
        pred_normal_counts.append(pred_normal_count)
        pred_anomaly_counts.append(pred_anomaly_count)
    
    # Create stacked bar chart
    fig = go.Figure()
    
    # Add bottom bar (predicted normal count)
    fig.add_trace(go.Bar(
        x=version_names,
        y=pred_normal_counts,
        name='Total Normal',
        marker_color=PALETTE["blue"],
        hovertemplate='Version: %{x}<br>Total Normal: %{y}<extra></extra>'
    ))
    
    # Add top bar (predicted anomalous count)
    fig.add_trace(go.Bar(
        x=version_names,
        y=pred_anomaly_counts,
        name='Total Anomalous',
        marker_color=PALETTE["red"],
        hovertemplate='Version: %{x}<br>Total Anomalous: %{y}<extra></extra>'
    ))
    
    # Update layout for stacked bars
    fig.update_layout(
        barmode='stack',
        title={"text": "Anomaly Risk Matrix", "font": {"size": 34, "color": PALETTE["text"], "weight": 700}, "x": 0.5},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=PALETTE["panel_soft"],
        margin={"l": 45, "r": 20, "t": 56, "b": 42},
        font={"color": PALETTE["text"]},
        xaxis={"title": "Model Version", "tickfont": {"size": 10}},
        yaxis={"title": "Count", "tickfont": {"size": 10}},
        legend={"title": "Prediction", "font": {"size": 10}, "bgcolor": PALETTE["panel_soft"], "bordercolor": "rgba(0,0,0,0.2)"},
        hoverlabel=dict(
            bgcolor=PALETTE["panel_soft"],
            font_size=12,
            font_color=PALETTE["text"]
        ),
        hovermode="x unified",
    )
    
    return fig


def make_scatter(dff, global_normal_df, features_selected):
    features_all = [f"V{i}" for i in range(1, 29)]
    fig = go.Figure()

    if not features_selected or len(features_selected) == 0:
        fig.update_layout(
            title={"text": "Anomaly Scatter Plot", "font": {"size": 34, "color": PALETTE["text"], "weight": 700}, "x": 0.5},
            annotations=[{
                "text": "Select features to start",
                "font": {"size": 18, "color": PALETTE["muted"]},
                "xref": "paper", "yref": "paper", "x": 0.5, "y": 0.5, "showarrow": False,
            }],
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=PALETTE["panel_soft"],
            margin={"l": 45, "r": 18, "t": 80, "b": 42}, font={"color": PALETTE["text"]},
        )
        return fig

    max_scatter = min(len(dff), 3000)
    scatter_df = dff.sample(n=max_scatter, random_state=42)

    normal_pts = scatter_df[scatter_df["Class"] == 0]
    anom_pts = scatter_df[scatter_df["Class"] == 1]

    if len(features_selected) == 1:
        f = features_selected[0]
        if len(normal_pts) > 0:
            fig.add_trace(
                go.Scatter(
                    x=normal_pts["Amount"], y=normal_pts[f], mode="markers",
                    marker={"color": PALETTE["blue"], "size": 5, "opacity": 0.6},
                    name="Normal",
                    hovertemplate="Amount: %{x}<br>" + f + ": %{y}<extra></extra>",
                )
            )
        if len(anom_pts) > 0:
            fig.add_trace(
                go.Scatter(
                    x=anom_pts["Amount"], y=anom_pts[f], mode="markers",
                    marker={"color": PALETTE["red"], "size": 5, "opacity": 0.7},
                    name="Anomalous",
                    hovertemplate="Amount: %{x}<br>" + f + ": %{y}<extra></extra>",
                )
            )
    else:
        for ft in features_selected:
            if len(normal_pts) > 0:
                fig.add_trace(
                    go.Scatter(
                        x=normal_pts["Amount"], y=normal_pts[ft], mode="markers",
                        marker={"color": PALETTE["blue"], "size": 5, "opacity": 0.6},
                        name="Normal",
                        hovertemplate="Amount: %{x}<br>" + ft + ": %{y}<extra></extra>",
                    )
                )
            if len(anom_pts) > 0:
                fig.add_trace(
                    go.Scatter(
                        x=anom_pts["Amount"], y=anom_pts[ft], mode="markers",
                        marker={"color": PALETTE["red"], "size": 5, "opacity": 0.7},
                        name="Anomalous",
                        hovertemplate="Amount: %{x}<br>" + ft + ": %{y}<extra></extra>",
                    )
                )

    return base_layout(fig, "Anomaly Scatter Plot", "Amount", "Value")
