import dash
import dash_bootstrap_components as dbc
from dash import Input, Output, dcc, html

from config import PALETTE, fmt_money
from data_lib.loader import df, feature_options, default_feature, min_date, max_date, amount_slider_max
from data_lib.filters import filter_df
from viz.layouts import kpi_card, chart_panel, base_layout
from viz.figures import (
    make_anomalies_time, make_class_dist,
    make_amount_dist, make_anom_amount_dist,
    make_risk_matrix, make_scatter,
)

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)
app.title = "Transaction Anomaly Detection Dashboard"


# --- Global normal data (for Isolation Forest training) ---
global_normal_df = df[df["Class"] == 0]


# ── Layout ─
app.layout = dbc.Container(
    [
        html.Div(
            [
                # --- Filter bar ---
                dbc.Row(
                    [
                        dbc.Col(
                            [
                                html.Div("Date", className="label"),
                                dcc.DatePickerRange(
                                    id="date-range", start_date=min_date, end_date=max_date,
                                    display_format="MMM DD", minimum_nights=0, updatemode="bothdates",
                                ),
                            ],
                            xs=12, sm=6, md=6, lg=3,
                        ),
                        dbc.Col(
                            [
                                html.Div("Amount Range", className="label"),
                                dbc.Row([
                                    dbc.Col([
                                        html.Div("Min", className="label"),
                                        dcc.Input(
                                            id="amount-min",
                                            type="number",
                                            min=0,
                                            max=amount_slider_max,
                                            step=100,
                                            value=0,
                                            debounce=True
                                        ),
                                    ], xs=6, sm=6, md=6, lg=6),
                                    dbc.Col([
                                        html.Div("Max", className="label"),
                                        dcc.Input(
                                            id="amount-max",
                                            type="number",
                                            min=0,
                                            max=amount_slider_max,
                                            step=100,
                                            value=amount_slider_max,
                                            debounce=True
                                        ),
                                    ], xs=6, sm=6, md=6, lg=6),
                                ]),
                            ],
                            xs=12, sm=6, md=6, lg=4,
                        ),
                        dbc.Col(
                            [
                                html.Div("Feature Selector", className="label"),
                                dcc.Dropdown(
                                    id="feature-select",
                                    options=[{"label": "TODOS", "value": "__all__"}] + [
                                        {"label": f, "value": f} for f in feature_options
                                    ],
                                    value=[default_feature],
                                    multi=True,
                                    placeholder="Select features...",
                                    className="feature-dropdown",
                                ),
                            ],
                            xs=12, sm=6, md=6, lg=3,
                        ),
                        dbc.Col(
                            [
                                html.Div("Anomalous Only", className="label"),
                                dbc.Checklist(
                                    id="anomaly-only", options=[{"label": "", "value": 1}],
                                    value=[], switch=True, className="anomaly-toggle",
                                ),
                            ],
                            xs=12, sm=6, md=6, lg=2,
                        ),
                    ],
                    className="filter-bar g-2 align-items-end",
                ),
                # --- KPI row ---
                dbc.Row(
                    [
                        dbc.Col(kpi_card("Total Transactions", "kpi-total", PALETTE["card_blue"]),
                                xs=6, sm=6, md=4, lg=2),
                        dbc.Col(kpi_card("Total Anomalous Cases", "kpi-anomalies", PALETTE["card_red"]),
                                xs=12, sm=6, md=4, lg=3),
                        dbc.Col(kpi_card("Anomaly Rate (%)", "kpi-rate", PALETTE["card_blue"]),
                                xs=4, sm=4, md=4, lg=2),
                        dbc.Col(kpi_card("Total Anomalous Amount", "kpi-amount", PALETTE["card_green"]),
                                xs=6, sm=6, md=4, lg=3),
                        dbc.Col(kpi_card("Average Anomalous Tx Value", "kpi-avg", PALETTE["card_blue"]),
                                xs=6, sm=6, md=4, lg=2),
                    ],
                    className="kpi-row g-2",
                ),
                # --- Chart rows ---
                dbc.Row(
                    [
                        dbc.Col(chart_panel("chart-anomalies-time"), xs=12, lg=6),
                        dbc.Col(chart_panel("chart-class-dist"), xs=12, lg=6),
                    ],
                    className="g-2 chart-row flex-fill",
                ),
                dbc.Row(
                    [
                        dbc.Col(chart_panel("chart-normal-amount"), xs=12, lg=6),
                        dbc.Col(chart_panel("chart-anom-amount"), xs=12, lg=6),
                    ],
                    className="g-2 chart-row flex-fill",
                ),
                dbc.Row(
                    [
                        dbc.Col(chart_panel("chart-corr"), xs=12, lg=6),
                        dbc.Col(chart_panel("chart-scatter"), xs=12, lg=6),
                    ],
                    className="g-2 chart-row flex-fill",
                ),
            ],
            className="dashboard-wrap",
        ),
    ],
    fluid=True, style={"padding": 0},
)


# ── TODOS toggle callback ──
@app.callback(Output("feature-select", "value"), Input("feature-select", "value"))
def toggle_todos_selection(selected_features):
    if not selected_features:
        return selected_features
    if "__all__" in selected_features:
        return feature_options
    return selected_features


# ── Main update callback ──
@app.callback(
    Output("kpi-total", "children"),
    Output("kpi-anomalies", "children"),
    Output("kpi-rate", "children"),
    Output("kpi-amount", "children"),
    Output("kpi-avg", "children"),
    Output("chart-anomalies-time", "figure"),
    Output("chart-class-dist", "figure"),
    Output("chart-normal-amount", "figure"),
    Output("chart-anom-amount", "figure"),
    Output("chart-corr", "figure"),
    Output("chart-scatter", "figure"),
    Input("date-range", "start_date"),
    Input("date-range", "end_date"),
    Input("amount-min", "value"),
    Input("amount-max", "value"),
    Input("anomaly-only", "value"),
    Input("feature-select", "value"),
)
def update_dashboard(start_date, end_date, amount_min, amount_max, anomaly_only, feature):
    # Handle None values for inputs
    if amount_min is None:
        amount_min = 0
    if amount_max is None:
        amount_max = amount_slider_max
    
    amount_range = [amount_min, amount_max]
    anomalous_only = 1 in (anomaly_only or [])
    features_selected = feature if feature else []

    dff = filter_df(df, start_date, end_date, amount_range, anomalous_only)
    fraud = dff[dff["Class"] == 1]
    normal = dff[dff["Class"] == 0]

    total_tx = len(dff)
    total_anom = len(fraud)
    anom_rate = (total_anom / total_tx * 100) if total_tx else 0
    total_anom_amount = fraud["Amount"].sum()
    avg_anom_amount = fraud["Amount"].mean() if total_anom else 0

    # Build figures via module functions
    fig_time = make_anomalies_time(fraud, start_date, end_date)
    fig_class = make_class_dist(len(normal), total_anom)
    fig_amount = make_amount_dist(normal) if len(normal) > 0 else make_amount_dist(dff)
    fig_anom = make_anom_amount_dist(fraud)
    fig_corr = make_risk_matrix(dff, normal, global_normal_df)
    fig_scatter = make_scatter(dff, global_normal_df, features_selected)

    return (
        f"{total_tx:,}", f"{total_anom:,}", f"{anom_rate:.2f}%",
        fmt_money(total_anom_amount), fmt_money(avg_anom_amount),
        fig_time, fig_class, fig_amount, fig_anom, fig_corr, fig_scatter,
    )


if __name__ == "__main__":
    app.run(debug=True, port=8050)
