import streamlit as st
import plotly.express as px
from db_connection import run_query

def show():
    st.markdown("<h1 style='color:#e94560;'>📊 Indicator Analysis</h1>", unsafe_allow_html=True)
    st.markdown("---")

    col1, col2 = st.columns(2)
    indicators = run_query("SELECT DISTINCT series_name FROM debt_data ORDER BY series_name LIMIT 100")

    with col1:
        selected_indicator = st.selectbox("📊 Select Indicator:", indicators['series_name'].tolist())
    with col2:
        year_range = st.slider("📅 Year Range:", 2000, 2024, (2000, 2024))

    # KPIs
    indicator_stats = run_query(f"""
        SELECT SUM(debt) as total, AVG(debt) as avg,
               MAX(debt) as max_val, MIN(debt) as min_val
        FROM debt_data WHERE series_name = '{selected_indicator}'
        AND country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
        AND year BETWEEN {year_range[0]} AND {year_range[1]}
    """)
    highest = run_query(f"""
        SELECT country_name, SUM(debt) as total_debt FROM debt_data
        WHERE series_name = '{selected_indicator}'
        AND country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
        AND year BETWEEN {year_range[0]} AND {year_range[1]}
        GROUP BY country_name ORDER BY total_debt DESC LIMIT 1
    """)
    lowest = run_query(f"""
        SELECT country_name, SUM(debt) as total_debt FROM debt_data
        WHERE series_name = '{selected_indicator}'
        AND country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
        AND debt > 0 AND year BETWEEN {year_range[0]} AND {year_range[1]}
        GROUP BY country_name ORDER BY total_debt ASC LIMIT 1
    """)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("💰 Total Debt", f"${indicator_stats.iloc[0,0]:.2e}")
    with col2:
        st.metric("📊 Average", f"${indicator_stats.iloc[0,1]:.2e}")
    with col3:
        st.metric("🏆 Highest Country", highest.iloc[0,0] if not highest.empty else "N/A")
    with col4:
        st.metric("📉 Lowest Country", lowest.iloc[0,0] if not lowest.empty else "N/A")

    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📈 Indicator Trend Over Years")
        trend = run_query(f"""
            SELECT year, SUM(debt) as total_debt FROM debt_data
            WHERE series_name = '{selected_indicator}'
            AND country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY year ORDER BY year
        """)
        fig = px.line(trend, x='year', y='total_debt',
                     markers=True,
                     color_discrete_sequence=['#00b4d8'],
                     template='plotly_dark',
                     title='Indicator Trend')
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                         plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🏆 Top 10 Countries for this Indicator")
        top_countries = run_query(f"""
            SELECT country_name, SUM(debt) as total_debt FROM debt_data
            WHERE series_name = '{selected_indicator}'
            AND country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY country_name ORDER BY total_debt DESC LIMIT 10
        """)
        fig2 = px.bar(top_countries, x='total_debt', y='country_name',
                     orientation='h', color='total_debt',
                     color_continuous_scale='Oranges', template='plotly_dark')
        fig2.update_layout(showlegend=False,
                          paper_bgcolor='rgba(0,0,0,0)',
                          plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig2, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🌳 Top 20 Indicators Treemap")
        treemap = run_query("""
            SELECT series_name, SUM(debt) as total_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY series_name ORDER BY total_debt DESC LIMIT 20
        """)
        fig3 = px.treemap(treemap, path=['series_name'], values='total_debt',
                         color='total_debt', color_continuous_scale='RdBu',
                         template='plotly_dark', title='Indicator Treemap')
        fig3.update_layout(paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        st.subheader("🔥 Heatmap — Top Countries vs Year")
        heatmap_data = run_query(f"""
            SELECT country_name, year, SUM(debt) as total_debt FROM debt_data
            WHERE series_name = '{selected_indicator}'
            AND country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            AND year BETWEEN {year_range[0]} AND {year_range[1]}
            GROUP BY country_name, year ORDER BY total_debt DESC LIMIT 150
        """)
        if not heatmap_data.empty:
            pivot = heatmap_data.pivot_table(
                index='country_name', columns='year',
                values='total_debt', fill_value=0)
            fig4 = px.imshow(pivot.head(15),
                            color_continuous_scale='RdBu',
                            template='plotly_dark',
                            title='Debt Heatmap (Top 15 Countries)')
            fig4.update_layout(paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig4, use_container_width=True)