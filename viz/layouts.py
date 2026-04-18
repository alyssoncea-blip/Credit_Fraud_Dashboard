from dash import dcc, html
from config.palette import PALETTE


def kpi_card(title, value_id, accent_color, icon=None):
    inner = []
    if icon:
        inner.append(html.Span(icon, className="kpi-icon"))
    inner.append(html.Div(title, className="kpi-title"))
    inner.append(html.Div(id=value_id, className="kpi-value"))
    return html.Div(
        inner,
        className=f"kpi-card {'kpi-card-warn' if icon else ''}",
        style={"borderColor": accent_color, "boxShadow": f"0 0 14px {accent_color}44"},
    )


def chart_panel(graph_id):
    return html.Div(
        [
            html.Div(
                [
                    html.Div(
                        "⋮",
                        className="chart-menu-btn",
                        id=f"{graph_id}-menu-btn",
                    ),
                    html.Div(
                        [
                            html.Div("Reset Axes", className="chart-menu-item", **{
                                "data-action": "reset-axes",
                                "data-graph": graph_id
                            }),
                            html.Div("Export PNG", className="chart-menu-item", **{
                                "data-action": "export-png",
                                "data-graph": graph_id
                            }),
                            html.Div("Auto Scale", className="chart-menu-item", **{
                                "data-action": "auto-scale",
                                "data-graph": graph_id
                            }),
                        ],
                        className="chart-menu-dropdown",
                        id=f"{graph_id}-menu-dropdown",
                    ),
                ],
                className="chart-menu-wrapper",
            ),
            dcc.Graph(
                id=graph_id,
                config={"displayModeBar": False},
                style={"height": "100%", "width": "100%"},
            ),
        ],
        className="chart-panel",
        style={"overflow": "hidden"},
    )


def base_layout(fig, title, x_title=None, y_title=None):
    fig.update_layout(
        title={
            "text": title,
            "font": {"size": 34, "color": PALETTE["text"], "weight": 700},
            "x": 0.5,
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=PALETTE["panel_soft"],
        margin={"l": 45, "r": 18, "t": 80, "b": 42},
        font={"color": PALETTE["text"]},
        legend={
            "bgcolor": "rgba(0,0,0,0)",
            "font": {"color": PALETTE["text"], "size": 12},
            "yanchor": "top",
            "y": 1.0,
        },
        xaxis={
            "title": x_title,
            "gridcolor": "rgba(140,170,220,0.16)",
            "zerolinecolor": "rgba(140,170,220,0.2)",
            "tickfont": {"size": 11},
            "title_font": {"size": 12},
        },
        yaxis={
            "title": y_title,
            "gridcolor": "rgba(140,170,220,0.16)",
            "zerolinecolor": "rgba(140,170,220,0.2)",
            "tickfont": {"size": 11},
            "title_font": {"size": 12},
        },
    )
    return fig
