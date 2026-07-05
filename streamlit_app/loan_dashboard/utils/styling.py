import streamlit as st

from utils import config


def inject_css() -> None:
    """Inject assets/style.css into the current page. Call this once near the top of
    every page's script, right after st.set_page_config()."""
    css_path = config.BASE_DIR / "assets" / "style.css"
    if css_path.exists():
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def nav_card(icon: str, title: str, description: str) -> str:
    """Return the HTML for one navigation card (used on the Home page)."""
    return f"""
    <div class="nav-card">
        <h4>{icon} {title}</h4>
        <p>{description}</p>
    </div>
    """
