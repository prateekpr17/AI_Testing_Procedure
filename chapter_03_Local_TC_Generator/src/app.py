"""Entry point for the AI Azure DevOps Test Case Generator.

Uses Streamlit's classic multipage layout: this file is the entry page and
pages/ is auto-discovered by Streamlit, so no navigation code is required here.
"""

from __future__ import annotations

import streamlit as st

from utils.config import load_config

st.set_page_config(page_title="AI Azure DevOps Test Generator", page_icon="🧪", layout="wide")


def main() -> None:
    load_config()
    st.title("🧪 AI Azure DevOps Test Generator")
    st.write("Use the sidebar to open **Test Generator** or **Settings**.")


if __name__ == "__main__":
    main()
