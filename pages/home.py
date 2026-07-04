import streamlit as st
import plotly.express as px
from db_connection import run_query
from datetime import datetime

def show():
    st.markdown("""
    <div style='text-align:center; padding:20px;
         background:linear-gradient(135deg, #1a1a2e, #16213e);
         border-radius:15px; border:1px solid #e94560; margin-bottom:20px;'>
        <h1 style='color:#e94560; font-size:40px;'>🌍 International Debt Analysis System</h1>
        <p style='color:#90e0ef; font-size:18px;'>Global Economic Data Analysis Dashboard</p>
        <p style='color:#90e0ef; font-size:14px;'>📅 {}</p>
    </div>
    """.format(datetime.now().strftime('%d %B %Y | %H:%M')), unsafe_allow_html=True)

    # KPI Row 1
    col1, col2, col3, col4 = st.columns(4)
    total_countries = run_query("""
        SELECT COUNT(DISTINCT country_code) as count FROM debt_data
        WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
    """)
    total_indicators = run_query("SELECT COUNT(DISTINCT series_code) as count FROM debt_data")
    total_debt = run_query("""
        SELECT SUM(debt) as total FROM debt_data
        WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
    """)
    total_records = run_query("SELECT COUNT(*) as count FROM debt_data")

    with col1:
        st.metric("🌍 Total Countries", f"{int(total_countries.iloc[0,0])}")
    with col2:
        st.metric("📊 Total Indicators", f"{int(total_indicators.iloc[0,0])}")
    with col3:
        st.metric("💰 Total Global Debt", f"${total_debt.iloc[0,0]:.2e}")
    with col4:
        st.metric("📋 Total Records", f"{int(total_records.iloc[0,0]):,}")

    # KPI Row 2
    col1, col2, col3, col4 = st.columns(4)
    stats = run_query("""
        SELECT AVG(debt) as avg_debt, MAX(debt) as max_debt, MIN(debt) as min_debt
        FROM debt_data
        WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
        AND debt > 0
    """)
    with col1:
        st.metric("📈 Average Debt", f"${stats.iloc[0,0]:.2e}")
    with col2:
        st.metric("⬆️ Maximum Debt", f"${stats.iloc[0,1]:.2e}")
    with col3:
        st.metric("⬇️ Minimum Debt", f"${stats.iloc[0,2]:.2e}")
    with col4:
        st.metric("📅 Year Range", "2000 - 2024")

    st.markdown("---")

    # Charts Row 1
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🗺️ Debt by Region")
        region_data = run_query("""
            SELECT cm.region, SUM(dd.debt) as total_debt
            FROM debt_data dd
            JOIN country_metadata cm ON dd.country_code = cm.code
            WHERE cm.row_type = 'Country'
            GROUP BY cm.region ORDER BY total_debt DESC
        """)
        fig = px.bar(region_data, x='total_debt', y='region',
                    orientation='h', color='total_debt',
                    color_continuous_scale='Reds', template='plotly_dark')
        fig.update_layout(showlegend=False, height=350,
                         paper_bgcolor='rgba(0,0,0,0)',
                         plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("📈 Global Debt Trend")
        trend_data = run_query("""
            SELECT year, SUM(debt) as total_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY year ORDER BY year
        """)
        fig2 = px.line(trend_data, x='year', y='total_debt',
                      markers=True,
                      color_discrete_sequence=['#e94560'],
                      template='plotly_dark')
        fig2.update_layout(height=350,
                          paper_bgcolor='rgba(0,0,0,0)',
                          plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig2, use_container_width=True)

    # Charts Row 2
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🥧 Debt by Income Group")
        income_data = run_query("""
            SELECT cm.income_group, SUM(dd.debt) as total_debt
            FROM debt_data dd
            JOIN country_metadata cm ON dd.country_code = cm.code
            WHERE cm.row_type = 'Country' AND cm.income_group != 'Unknown'
            GROUP BY cm.income_group ORDER BY total_debt DESC
        """)
        fig3 = px.pie(income_data, values='total_debt', names='income_group',
                     color_discrete_sequence=px.colors.sequential.RdBu,
                     template='plotly_dark')
        fig3.update_layout(height=350, paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        st.subheader("🏆 Top 10 Countries")
        top10 = run_query("""
            SELECT country_name, SUM(debt) as total_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY total_debt DESC LIMIT 10
        """)
        fig4 = px.bar(top10, x='total_debt', y='country_name',
                     orientation='h', color='total_debt',
                     color_continuous_scale='Blues', template='plotly_dark')
        fig4.update_layout(showlegend=False, height=350,
                          paper_bgcolor='rgba(0,0,0,0)',
                          plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig4, use_container_width=True)