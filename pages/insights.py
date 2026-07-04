import streamlit as st
import plotly.express as px
from db_connection import run_query

def show():
    st.markdown("<h1 style='color:#e94560;'>💡 Insights & Report</h1>", unsafe_allow_html=True)
    st.markdown("#### Professional Data-Driven Report on International Debt")
    st.markdown("---")

    st.subheader("🔑 Top 10 Key Findings")

    findings = [
        ("🏆", "China is the most indebted country",
         "China's total debt is approximately 3x higher than India (2nd ranked), driven by massive Belt and Road Initiative lending and infrastructure investment."),
        ("🌍", "East Asia & Pacific leads regional debt",
         "This region contributes the highest total debt globally, primarily due to China, Indonesia, and Thailand's large economies."),
        ("💹", "Upper Middle Income countries carry most debt",
         "Upper middle income countries collectively have the highest external debt, reflecting active participation in international financial markets."),
        ("📈", "Global debt quadrupled (2000-2024)",
         "Total global debt grew from approximately $4 trillion in 2000 to over $16 trillion in 2024, showing consistent upward growth."),
        ("📊", "GNI is the top debt indicator",
         "Gross National Income dominates all debt indicators by total value, capturing economy-wide financial flows across all countries."),
        ("🏝️", "Tonga has the lowest total debt",
         "Small Pacific island nations like Tonga, Vanuatu, and Sao Tome & Principe have the lowest external debt due to their small economic size."),
        ("⚠️", "China 2021 spike is a real-world pattern",
         "China's debt peaked in 2021 then dropped slightly — reflecting Belt and Road restructuring, USD exchange rate effects, and post-COVID normalization."),
        ("🔍", "Iran has the most data footnotes",
         "IRN (Iran) has the most footnotes/revisions — reflecting international sanctions affecting data collection and reporting methodology."),
        ("📋", "FDI is the most revised indicator",
         "Foreign Direct Investment (BX.KLT.DINV.CD.DT) has over 1,200 footnotes — the most complex indicator due to varying national methodologies."),
        ("📉", "2009-2010 saw peak data revisions",
         "The Global Financial Crisis triggered massive data revisions across all countries, visible as a spike in the year-wise footnote distribution.")
    ]

    for i, (icon, title, description) in enumerate(findings):
        with st.expander(f"{icon} Finding {i+1}: {title}"):
            st.markdown(f"**{description}**")

    st.markdown("---")

    st.subheader("💼 Business Recommendations")
    col1, col2 = st.columns(2)
    with col1:
        st.warning("""
        **⚠️ Risk Observations:**
        - China's debt trajectory needs monitoring
        - Sub-Saharan Africa shows rising debt levels
        - Low income countries have limited debt servicing capacity
        - High footnote countries (Iran, Somalia) need data quality attention
        """)
    with col2:
        st.success("""
        **✅ Positive Indicators:**
        - Most countries show stable debt growth patterns
        - East Asia Pacific shows strong economic activity
        - Upper middle income countries managing debt well
        - Global debt tracking has improved since 2000
        """)

    st.markdown("---")
    st.subheader("📊 Summary Visualizations")

    col1, col2 = st.columns(2)
    with col1:
        debt_cat = run_query("""
            SELECT
            CASE
                WHEN SUM(debt) > 1000000000000 THEN '🔴 High Debt'
                WHEN SUM(debt) > 100000000000 THEN '🟡 Medium Debt'
                ELSE '🟢 Low Debt'
            END as category,
            COUNT(*) as count
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name
        """)
        cat_sum = debt_cat.groupby('category').sum().reset_index()
        fig = px.pie(cat_sum, values='count', names='category',
                    template='plotly_dark',
                    title='Countries by Debt Category',
                    color_discrete_map={
                        '🔴 High Debt': '#e94560',
                        '🟡 Medium Debt': '#f5a623',
                        '🟢 Low Debt': '#7ed321'
                    })
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        growth = run_query("""
            SELECT year, SUM(debt) as total_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY year ORDER BY year
        """)
        fig2 = px.area(growth, x='year', y='total_debt',
                      color_discrete_sequence=['#e94560'],
                      template='plotly_dark',
                      title='Global Debt Growth (2000-2024)')
        fig2.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                          plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")
    st.subheader("🔮 Future Work")
    st.info("""
    - **Predictive Modeling:** Use machine learning to forecast future debt trends
    - **Real-time Data:** Connect to World Bank live API for up-to-date analysis
    - **Comparative Analysis:** Add GDP data to calculate debt-to-GDP ratios
    - **Alert System:** Build automated alerts for countries crossing debt thresholds
    - **Country Risk Scoring:** Develop a composite risk score for each country
    """)