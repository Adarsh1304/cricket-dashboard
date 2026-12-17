"""Look and feel: colours and CSS. No data, no charts."""
import streamlit as st

INK, MUTED = "#1d1d1f", "#6e6e73"
ACCENT, NEUTRAL, SURFACE = "#0071e3", "#b4b4bb", "#ffffff"
PAGE, GRID, AXIS = "#f5f5f7", "#ececf0", "#c7c7cc"
FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', Inter, 'Segoe UI', Helvetica, Arial, sans-serif"

CSS = f"""
<style>
  .block-container {{ max-width: 1180px; padding-top: 2.5rem; padding-bottom: 4rem; }}
  [data-testid="stHeader"] {{ background: transparent; }}
  h1 {{ font-weight: 700 !important; letter-spacing: -0.025em; padding: 0 !important; }}
  h3 {{ font-size: 1.06rem !important; font-weight: 600 !important; letter-spacing: -0.01em;
        padding: 0 0 .35rem !important; }}
  .stApp {{ background: {PAGE}; }}

  /* Cards: every keyed container whose key starts with "card" */
  [class*="st-key-card"], [data-testid="stMetric"] {{
    background: {SURFACE}; border: none !important; border-radius: 18px !important;
    box-shadow: 0 1px 2px rgba(0,0,0,.04), 0 4px 16px rgba(0,0,0,.04);
  }}
  [class*="st-key-card"] {{ padding: 1.25rem 1.4rem; }}
  [data-testid="stMetric"] {{ padding: 1rem 1.15rem; }}
  [data-testid="stMetricLabel"] {{ color: {MUTED}; }}
  [data-testid="stMetricValue"] {{ font-weight: 600; letter-spacing: -0.02em; }}
  [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {{ color: {MUTED}; opacity: 1; }}

  /* Segmented controls: grey track, white raised thumb */
  [data-testid="stButtonGroup"] [role="radiogroup"] {{ background: #e6e6ea; border-radius: 10px; padding: 2px; gap: 0; }}
  [data-testid="stButtonGroup"] button {{ border: none !important; background: transparent !important;
    color: {INK} !important; border-radius: 8px !important; margin: 0 !important; }}
  [data-testid="stButtonGroup"] button[aria-checked="true"] {{
    background: {SURFACE} !important; box-shadow: 0 1px 3px rgba(0,0,0,.14); font-weight: 600; }}
</style>
"""


def apply():
    st.html(CSS)
