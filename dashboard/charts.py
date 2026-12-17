"""Plotly figures. Each function takes a ready-made table and returns a figure."""
import pandas as pd
import plotly.graph_objects as go

from cricket import config
from .theme import ACCENT, AXIS, FONT, GRID, INK, MUTED, NEUTRAL, SURFACE

CONFIG = {"displayModeBar": False}


def _layout(fig: go.Figure, height: int, **kw) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=4, r=4, t=34, b=4), bargap=0.35, bargroupgap=0.08,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=13, color=MUTED), barcornerradius=4,
        hoverlabel=dict(bgcolor=SURFACE, bordercolor=AXIS, font=dict(family=FONT, color=INK)),
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", font=dict(color=MUTED)), **kw)
    fig.update_xaxes(showgrid=False, linecolor=AXIS, automargin=True, fixedrange=True, title_font_size=13)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True, fixedrange=True, title_font_size=13)
    return fig


def phase_bars(player: pd.DataFrame, field: pd.DataFrame, metric: str, name: str,
               field_name: str, digits: int = 0) -> go.Figure:
    """One metric per phase, player against the field. Thin samples are faded."""
    p = player.set_index("phase").reindex(config.PHASES)
    f = field.set_index("phase").reindex(config.PHASES)
    balls = p["balls"].fillna(0).astype(int)
    thin = balls < config.MIN_BALLS_PHASE
    x = [f"{ph}<br>{b} balls{' *' if t else ''}" for ph, b, t in zip(config.PHASES, balls, thin)]
    text = [f"{v:.{digits}f}" if pd.notna(v) else "–" for v in p[metric]]
    fig = go.Figure([
        go.Bar(x=x, y=p[metric], name=name, text=text, textposition="outside", cliponaxis=False,
               textfont=dict(color=INK), hovertemplate="%{y:.2f}",
               marker=dict(color=ACCENT, opacity=[0.4 if t else 1 for t in thin])),
        go.Bar(x=x, y=f[metric], name=field_name, marker_color=NEUTRAL,
               hovertemplate="%{y:.2f}"),
    ])
    top = max(p[metric].max() if p[metric].notna().any() else 0, f[metric].max())
    return _layout(fig, 290, barmode="group", hovermode="x unified",
                   yaxis=dict(range=[0, top * 1.14], nticks=5))


def form(log: pd.DataFrame, metric: str, label: str, window: int = 5) -> go.Figure:
    """Bars per match plus a rolling mean once there are enough matches."""
    x = [str(m) for m in log["match_no"]]
    hover = [f"Match {m} v {o}<br>{d:%d %b}" for m, o, d in
             zip(log["match_no"], log["opponent"], log["date"])]
    many = len(log) >= window
    fig = go.Figure(go.Bar(
        x=x, y=log[metric], name=f"{label} per match", customdata=hover,
        marker_color="#a9cdf5" if many else ACCENT,
        hovertemplate="%{customdata}<br><b>%{y}</b> " + label.lower() + "<extra></extra>"))
    if many:
        fig.add_scatter(x=x, y=log[metric].rolling(window).mean(), mode="lines",
                        name=f"{window}-match mean", line=dict(color=ACCENT, width=2),
                        hovertemplate=f"{window}-match mean: " + "%{y:.1f}<extra></extra>")
    fig = _layout(fig, 290, showlegend=many, hovermode="closest")
    fig.update_xaxes(type="category", title="Match number")
    fig.update_yaxes(rangemode="tozero", nticks=5, tickformat=",d")
    return fig


def scatter(t: pd.DataFrame, who: str, x: str, y: str, x_label: str, y_label: str,
            highlight: list[str], better: str) -> go.Figure:
    """All qualifying players in grey, the chosen ones in blue with their name."""
    picked = t[who].isin(highlight)
    hover = "<b>%{customdata}</b><br>" + x_label + " %{x:.1f}<br>" + y_label + " %{y:.1f}<extra></extra>"
    fig = go.Figure()
    for mask, color, size, mode in [(~picked, NEUTRAL, 10, "markers"),
                                    (picked, ACCENT, 13, "markers+text")]:
        s = t[mask]
        fig.add_scatter(x=s[x], y=s[y], mode=mode, customdata=s[who], text=s[who],
                        textposition="top center", textfont=dict(color=INK), showlegend=False,
                        cliponaxis=False, hovertemplate=hover,
                        marker=dict(color=color, size=size, line=dict(color=SURFACE, width=2)))
    for axis, value in [("v", t[x].median()), ("h", t[y].median())]:
        line = dict(color=MUTED, width=1.5, dash="6px,4px")
        note = dict(annotation_text=f"median {value:.1f}", annotation_font_color=MUTED)
        if axis == "v":
            fig.add_vline(value, line=line, layer="below", annotation_position="top right", **note)
        else:
            fig.add_hline(value, line=line, layer="below", annotation_position="bottom right", **note)
    _layout(fig, 460, hovermode="closest")
    fig.update_xaxes(title=x_label, showgrid=True, gridcolor=GRID, zeroline=False)
    fig.update_yaxes(title=y_label)
    fig.add_annotation(text=better, xref="paper", yref="paper", x=0, y=1.07, showarrow=False,
                       xanchor="left", font=dict(color=MUTED))
    return fig
