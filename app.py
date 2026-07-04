import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="International Debt Analysis",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
/* Hide default multipage navigation */
[data-testid="stSidebarNav"] {
    display: none;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
}
[data-testid="stSidebar"] * {
    color: white !important;
}

/* Metric cards */
[data-testid="metric-container"] {
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    border: 1px solid #e94560;
    border-radius: 10px;
    padding: 15px;
}

/* Headers */
h1 { color: #e94560 !important; }
h2 { color: #00b4d8 !important; }
h3 { color: #90e0ef !important; }

/* Tab styling */
.stTabs [data-baseweb="tab"] {
    background-color: #1a1a2e;
    color: white;
    border-radius: 5px;
    margin: 2px;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background-color: #e94560;
    color: white;
}

/* Button styling */
.stButton > button {
    background: linear-gradient(135deg, #e94560, #0f3460);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 25px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:30px 10px 20px 10px;'>
        <h2 style='color:#e94560; font-size:24px; margin:0;'>🌍 International</h2>
        <h2 style='color:#e94560; font-size:24px; margin:0;'>Debt Analysis</h2>
        <hr style='border:1px solid #e94560; margin-top:15px;'>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["🏠 Home & Overview",
         "🌍 Country Analysis",
         "📊 Indicator Analysis",
         "📈 EDA & Visual Analytics",
         "🗄️ SQL Query Explorer",
         "💡 Insights & Report"]
    )

# Page routing
if page == "🏠 Home & Overview":
    from pages.home import show
    show()
elif page == "🌍 Country Analysis":
    from pages.country import show
    show()
elif page == "📊 Indicator Analysis":
    from pages.indicator import show
    show()
elif page == "📈 EDA & Visual Analytics":
    from pages.eda import show
    show()
elif page == "🗄️ SQL Query Explorer":
    from pages.sql_queries import show
    show()
elif page == "💡 Insights & Report":
    from pages.insights import show
    show()