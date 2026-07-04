import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from db_connection import run_query

def show():

    st.markdown("<h1 style='color:#e94560;'>🌍 Country Analysis</h1>", unsafe_allow_html=True)
    st.markdown("---")

    # -------------------------------
    # Filters
    # -------------------------------

    col1, col2 = st.columns(2)

    countries = run_query("""
        SELECT DISTINCT country_name
        FROM debt_data
        WHERE country_code IN (
            SELECT code
            FROM country_metadata
            WHERE row_type='Country'
        )
        ORDER BY country_name
    """)

    with col1:
        selected_country = st.selectbox(
            "🌍 Select Country",
            countries["country_name"].tolist()
        )

    with col2:
        year_range = st.slider(
            "📅 Year Range",
            2000,
            2024,
            (2000, 2024)
        )

    # -------------------------------
    # Country Profile
    # -------------------------------

    profile = run_query(f"""
        SELECT
            region,
            income_group,
            lending_category,
            currency_unit,
            long_name
        FROM country_metadata
        WHERE code=(
            SELECT DISTINCT country_code
            FROM debt_data
            WHERE country_name='{selected_country}'
            LIMIT 1
        )
    """)

    country_stats = run_query(f"""
        SELECT
            SUM(debt) total_debt,
            AVG(debt) avg_debt,
            MAX(debt) max_debt,
            COUNT(*) records
        FROM debt_data
        WHERE country_name='{selected_country}'
        AND year BETWEEN {year_range[0]} AND {year_range[1]}
    """)

    st.subheader(f"📋 {selected_country} Profile")

    c1,c2,c3,c4 = st.columns(4)

    with c1:
        st.metric("💰 Total Debt",
                  f"${country_stats.iloc[0,0]:,.0f}")

    with c2:
        st.metric("📊 Average Debt",
                  f"${country_stats.iloc[0,1]:,.0f}")

    with c3:
        st.metric("⬆️ Maximum Debt",
                  f"${country_stats.iloc[0,2]:,.0f}")

    with c4:
        st.metric("📑 Records",
                  int(country_stats.iloc[0,3]))

    if not profile.empty:

        c1,c2,c3 = st.columns(3)

        with c1:
            st.info(f"🌎 Region : {profile.iloc[0,0]}")

        with c2:
            st.info(f"💹 Income Group : {profile.iloc[0,1]}")

        with c3:
            st.info(f"🏦 Lending : {profile.iloc[0,2]}")

    st.markdown("---")

    # -------------------------------
    # Charts Row 1
    # -------------------------------

    left,right = st.columns(2)

    with left:

        st.subheader("📈 Debt Trend")

        trend = run_query(f"""
            SELECT
                year,
                SUM(debt) total_debt
            FROM debt_data
            WHERE country_name='{selected_country}'
            AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY year
            ORDER BY year
        """)

        fig = px.line(
            trend,
            x="year",
            y="total_debt",
            markers=True,
            template="plotly_dark",
            color_discrete_sequence=["#e94560"]
        )

        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )

        st.plotly_chart(fig,use_container_width=True)

    with right:

        st.subheader("📊 Top Indicators")

        indicators = run_query(f"""
            SELECT
                series_name,
                SUM(debt) total_debt
            FROM debt_data
            WHERE country_name='{selected_country}'
            AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY series_name
            ORDER BY total_debt DESC
            LIMIT 10
        """)

        fig2 = px.bar(
            indicators,
            x="total_debt",
            y="series_name",
            orientation="h",
            color="total_debt",
            color_continuous_scale="Greens",
            template="plotly_dark"
        )

        fig2.update_layout(
            showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )

        st.plotly_chart(fig2,use_container_width=True)

    # -------------------------------
    

    # -------------------------------
    # Download Data
    # -------------------------------

    st.subheader("⬇️ Download Country Dataset")

    country_data = run_query(f"""
        SELECT *
        FROM debt_data
        WHERE country_name='{selected_country}'
        AND year BETWEEN {year_range[0]} AND {year_range[1]}
    """)

    st.download_button(
        "📥 Download CSV",
        country_data.to_csv(index=False),
        file_name=f"{selected_country}_debt_data.csv",
        mime="text/csv"
    )
