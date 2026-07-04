import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from db_connection import run_query

def show():
    st.markdown("<h1 style='color:#e94560;'>📈 Exploratory Data Analysis</h1>", unsafe_allow_html=True)
    st.markdown("#### Professional Visual Analytics of International Debt Data")
    st.markdown("---")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🌍 Country Analysis",
        "📊 Indicator Analysis",
        "🗺️ Region Analysis",
        "📈 Year Analysis",
        "🔍 Outlier & Distribution"
    ])

    with tab1:
        st.subheader("🏆 Top 10 Countries by Total Debt")
        top10 = run_query("""
            SELECT country_name, SUM(debt) as total_debt
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY total_debt DESC LIMIT 10
        """)
        fig = px.bar(top10, x='total_debt', y='country_name',
                    orientation='h', color='total_debt',
                    color_continuous_scale='Reds', template='plotly_dark',
                    title='Top 10 Countries by Total Debt')
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("📉 Bottom 10 Countries by Total Debt")
        bottom10 = run_query("""
            SELECT country_name, SUM(debt) as total_debt
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY total_debt ASC LIMIT 10
        """)
        fig2 = px.bar(bottom10, x='total_debt', y='country_name',
                     orientation='h', color='total_debt',
                     color_continuous_scale='Blues', template='plotly_dark',
                     title='Bottom 10 Countries by Total Debt')
        fig2.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig2, use_container_width=True)

        st.subheader("🌍 Top 5 Countries Debt Trend")
        top5_trend = run_query("""
            WITH top5 AS (
                SELECT country_name FROM debt_data
                WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
                GROUP BY country_name ORDER BY SUM(debt) DESC LIMIT 5
            )
            SELECT dd.country_name, dd.year, SUM(dd.debt) as total_debt
            FROM debt_data dd WHERE dd.country_name IN (SELECT country_name FROM top5)
            GROUP BY dd.country_name, dd.year ORDER BY dd.year
        """)
        fig3 = px.line(top5_trend, x='year', y='total_debt',
                      color='country_name', markers=True,
                      template='plotly_dark',
                      title='Top 5 Countries Debt Trend (2000-2024)')
        fig3.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig3, use_container_width=True)

    with tab2:
        st.subheader("📊 Top 10 Indicators by Total Debt")
        top_ind = run_query("""
            SELECT series_name, SUM(debt) as total_debt
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY series_name ORDER BY total_debt DESC LIMIT 10
        """)
        fig4 = px.bar(top_ind, x='total_debt', y='series_name',
                     orientation='h', color='total_debt',
                     color_continuous_scale='Greens', template='plotly_dark',
                     title='Top 10 Indicators')
        fig4.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig4, use_container_width=True)

        st.subheader("🌳 Treemap — All Indicators")
        treemap = run_query("""
            SELECT series_name, SUM(debt) as total_debt
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY series_name ORDER BY total_debt DESC LIMIT 20
        """)
        fig5 = px.treemap(treemap, path=['series_name'], values='total_debt',
                         color='total_debt', color_continuous_scale='RdBu',
                         template='plotly_dark', title='Indicator Treemap')
        fig5.update_layout(paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig5, use_container_width=True)

        st.subheader("⚙️ Aggregation Method Distribution")
        agg = run_query("""
            SELECT aggregation_method, COUNT(*) as count
            FROM series_metadata GROUP BY aggregation_method
        """)
        fig6 = px.pie(agg, values='count', names='aggregation_method',
                     template='plotly_dark', title='Aggregation Methods')
        fig6.update_layout(paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig6, use_container_width=True)

    with tab3:
        st.subheader("🗺️ Total Debt by Region")
        region = run_query("""
            SELECT cm.region, SUM(dd.debt) as total_debt
            FROM debt_data dd JOIN country_metadata cm ON dd.country_code = cm.code
            WHERE cm.row_type = 'Country'
            GROUP BY cm.region ORDER BY total_debt DESC
        """)
        fig7 = px.bar(region, x='total_debt', y='region',
                     orientation='h', color='total_debt',
                     color_continuous_scale='Oranges', template='plotly_dark',
                     title='Debt by Region')
        fig7.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig7, use_container_width=True)

        st.subheader("💹 Debt by Income Group")
        income = run_query("""
            SELECT cm.income_group, SUM(dd.debt) as total_debt
            FROM debt_data dd JOIN country_metadata cm ON dd.country_code = cm.code
            WHERE cm.row_type = 'Country' AND cm.income_group != 'Unknown'
            GROUP BY cm.income_group ORDER BY total_debt DESC
        """)
        fig8 = px.pie(income, values='total_debt', names='income_group',
                     template='plotly_dark', title='Debt by Income Group',
                     color_discrete_sequence=px.colors.sequential.Purples_r)
        fig8.update_layout(paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig8, use_container_width=True)

        st.subheader("🌍 Sunburst — Region & Income Group")
        sunburst = run_query("""
            SELECT cm.region, cm.income_group, SUM(dd.debt) as total_debt
            FROM debt_data dd JOIN country_metadata cm ON dd.country_code = cm.code
            WHERE cm.row_type = 'Country' AND cm.income_group != 'Unknown'
            GROUP BY cm.region, cm.income_group ORDER BY total_debt DESC
        """)
        fig9 = px.sunburst(sunburst, path=['region', 'income_group'],
                          values='total_debt', color='total_debt',
                          color_continuous_scale='RdBu', template='plotly_dark',
                          title='Region & Income Group Sunburst')
        fig9.update_layout(paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig9, use_container_width=True)

    with tab4:
        st.subheader("📈 Global Debt Trend (2000-2024)")
        trend = run_query("""
            SELECT year, SUM(debt) as total_debt
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY year ORDER BY year
        """)
        fig10 = px.area(trend, x='year', y='total_debt',
                       color_discrete_sequence=['#e94560'],
                       template='plotly_dark',
                       title='Global Debt Growth (2000-2024)')
        fig10.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig10, use_container_width=True)

        st.subheader("📊 Year-wise Footnote Distribution")
        footnotes = run_query("""
            SELECT year, COUNT(*) as count
            FROM footnotes WHERE year IS NOT NULL
            GROUP BY year ORDER BY year
        """)
        fig11 = px.bar(footnotes, x='year', y='count',
                      color='count', color_continuous_scale='Blues',
                      template='plotly_dark',
                      title='Year-wise Footnote Distribution')
        fig11.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig11, use_container_width=True)

    with tab5:
        st.subheader("📦 Debt Distribution (Box Plot)")
        box_data = run_query("""
            SELECT cm.region, dd.debt
            FROM debt_data dd JOIN country_metadata cm ON dd.country_code = cm.code
            WHERE cm.row_type = 'Country' AND dd.debt > 0
            AND dd.debt < 1000000000000
            LIMIT 10000
        """)
        fig12 = px.box(box_data, x='region', y='debt',
                      color='region', template='plotly_dark',
                      title='Debt Distribution by Region (Box Plot)')
        fig12.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig12, use_container_width=True)

        st.subheader("🔵 Scatter Plot — Country vs Debt")
        scatter = run_query("""
            SELECT country_name, SUM(debt) as total_debt,
                   COUNT(DISTINCT series_code) as indicator_count
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY total_debt DESC LIMIT 50
        """)
        fig13 = px.scatter(scatter, x='indicator_count', y='total_debt',
                          color='total_debt', size='total_debt',
                          hover_name='country_name',
                          color_continuous_scale='Reds',
                          template='plotly_dark',
                          title='Country: Indicators vs Total Debt')
        fig13.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig13, use_container_width=True)

        st.subheader("📊 Debt Categories Distribution")
        categories = run_query("""
            SELECT
            CASE
                WHEN SUM(debt) > 1000000000000 THEN '🔴 High Debt'
                WHEN SUM(debt) > 100000000000 THEN '🟡 Medium Debt'
                ELSE '🟢 Low Debt'
            END as debt_category,
            COUNT(*) as country_count
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name
        """)
        cat_summary = categories.groupby('debt_category').sum().reset_index()
        fig14 = px.pie(cat_summary, values='country_count', names='debt_category',
                      template='plotly_dark',
                      color_discrete_map={
                          '🔴 High Debt': '#e94560',
                          '🟡 Medium Debt': '#f5a623',
                          '🟢 Low Debt': '#7ed321'
                      },
                      title='Countries by Debt Category')
        fig14.update_layout(paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig14, use_container_width=True)