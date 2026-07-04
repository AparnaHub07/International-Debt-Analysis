import streamlit as st
import plotly.express as px
from db_connection import run_query

def show():
    st.markdown("<h1 style='color:#e94560;'>🗄️ SQL Query Explorer</h1>", unsafe_allow_html=True)
    st.markdown("#### All 30 Analytical SQL Queries — Interactive Explorer")
    st.markdown("---")

    basic_queries = {
        "1. Retrieve all distinct country names": """
            SELECT DISTINCT country_name FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            ORDER BY country_name""",
        "2. Count total number of countries": """
            SELECT COUNT(DISTINCT country_code) as total_countries FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')""",
        "3. Find total number of indicators": """
            SELECT COUNT(DISTINCT series_code) as total_indicators FROM debt_data""",
        "4. Display first 10 records": """
            SELECT * FROM debt_data LIMIT 10""",
        "5. Calculate total global debt": """
            SELECT SUM(debt) as total_global_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')""",
        "6. List all unique indicator names": """
            SELECT DISTINCT series_name FROM debt_data ORDER BY series_name""",
        "7. Number of records for each country": """
            SELECT country_name, COUNT(*) as record_count FROM debt_data
            GROUP BY country_name ORDER BY record_count DESC""",
        "8. Records where debt > 1 billion USD": """
            SELECT * FROM debt_data WHERE debt > 1000000000 ORDER BY debt DESC LIMIT 20""",
        "9. Min, Max and Average debt values": """
            SELECT MIN(debt) as min_debt, MAX(debt) as max_debt, AVG(debt) as avg_debt
            FROM debt_data""",
        "10. Count total number of records": """
            SELECT COUNT(*) as total_records FROM debt_data"""
    }

    intermediate_queries = {
        "11. Total debt for each country": """
            SELECT country_name, SUM(debt) as total_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY total_debt DESC""",
        "12. Top 10 countries with highest total debt": """
            SELECT country_name, SUM(debt) as total_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY total_debt DESC LIMIT 10""",
        "13. Average debt per country": """
            SELECT country_name, AVG(debt) as avg_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY avg_debt DESC""",
        "14. Total debt for each indicator": """
            SELECT series_name, SUM(debt) as total_debt FROM debt_data
            GROUP BY series_name ORDER BY total_debt DESC""",
        "15. Indicator with highest total debt": """
            SELECT series_name, SUM(debt) as total_debt FROM debt_data
            GROUP BY series_name ORDER BY total_debt DESC LIMIT 1""",
        "16. Country with lowest total debt": """
            SELECT country_name, SUM(debt) as total_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY total_debt ASC LIMIT 1""",
        "17. Total debt for each country and indicator": """
            SELECT country_name, series_name, SUM(debt) as total_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name, series_name ORDER BY total_debt DESC LIMIT 20""",
        "18. Count indicators per country": """
            SELECT country_name, COUNT(DISTINCT series_code) as indicator_count FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY indicator_count DESC""",
        "19. Countries above global average debt": """
            SELECT country_name, SUM(debt) as total_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name
            HAVING SUM(debt) > (SELECT AVG(debt) FROM debt_data)
            ORDER BY total_debt DESC""",
        "20. Rank countries by total debt": """
            SELECT country_name, SUM(debt) as total_debt,
            RANK() OVER (ORDER BY SUM(debt) DESC) as debt_rank FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY debt_rank"""
    }

    advanced_queries = {
        "21. Top 5 indicators contributing most to global debt": """
            SELECT series_name, SUM(debt) as total_debt,
            ROUND((SUM(debt) / (SELECT SUM(debt) FROM debt_data) * 100)::numeric, 2) as percentage
            FROM debt_data GROUP BY series_name ORDER BY total_debt DESC LIMIT 5""",
        "22. Percentage contribution of each country": """
            SELECT country_name, SUM(debt) as total_debt,
            ROUND((SUM(debt) / (SELECT SUM(debt) FROM debt_data) * 100)::numeric, 4) as percentage
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY percentage DESC""",
        "23. Top 3 countries for each indicator": """
            SELECT series_name, country_name, total_debt, rank FROM (
                SELECT series_name, country_name, SUM(debt) as total_debt,
                RANK() OVER (PARTITION BY series_name ORDER BY SUM(debt) DESC) as rank
                FROM debt_data
                WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
                GROUP BY series_name, country_name
            ) ranked WHERE rank <= 3 ORDER BY series_name, rank LIMIT 30""",
        "24. Difference between max and min debt per country": """
            SELECT country_name, MAX(debt) as max_debt, MIN(debt) as min_debt,
            MAX(debt) - MIN(debt) as debt_range FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY debt_range DESC""",
        "25. View for top 10 countries with highest debt": """
            CREATE OR REPLACE VIEW top10_countries_view AS
            SELECT country_name, SUM(debt) as total_debt FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY total_debt DESC LIMIT 10;
            SELECT * FROM top10_countries_view""",
        "26. Categorize countries into High/Medium/Low debt": """
            SELECT country_name, SUM(debt) as total_debt,
            CASE
                WHEN SUM(debt) > 1000000000000 THEN 'High Debt'
                WHEN SUM(debt) > 100000000000 THEN 'Medium Debt'
                ELSE 'Low Debt'
            END as debt_category FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name ORDER BY total_debt DESC""",
        "27. Cumulative debt per country (Window Function)": """
            SELECT country_name, year, SUM(debt) as yearly_debt,
            SUM(SUM(debt)) OVER (PARTITION BY country_name ORDER BY year) as cumulative_debt
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name, year ORDER BY country_name, year LIMIT 50""",
        "28. Indicators where average debt > overall average": """
            SELECT series_name, AVG(debt) as avg_debt FROM debt_data
            GROUP BY series_name
            HAVING AVG(debt) > (SELECT AVG(debt) FROM debt_data)
            ORDER BY avg_debt DESC""",
        "29. Countries contributing more than 5% of global debt": """
            SELECT country_name, SUM(debt) as total_debt,
            ROUND((SUM(debt) / (SELECT SUM(debt) FROM debt_data) * 100)::numeric, 2) as percentage
            FROM debt_data
            WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
            GROUP BY country_name
            HAVING (SUM(debt) / (SELECT SUM(debt) FROM debt_data) * 100) > 5
            ORDER BY percentage DESC""",
        "30. Most dominant indicator for each country": """
            SELECT country_name, series_name, total_debt FROM (
                SELECT country_name, series_name, SUM(debt) as total_debt,
                RANK() OVER (PARTITION BY country_name ORDER BY SUM(debt) DESC) as rank
                FROM debt_data
                WHERE country_code IN (SELECT code FROM country_metadata WHERE row_type = 'Country')
                GROUP BY country_name, series_name
            ) ranked WHERE rank = 1 ORDER BY total_debt DESC LIMIT 20"""
    }

    # Tabs for Basic, Intermediate, Advanced
    tab1, tab2, tab3 = st.tabs(["🔵 Basic Queries (10)", "🟡 Intermediate Queries (10)", "🔴 Advanced Queries (10)"])

    def display_query_tab(queries_dict):
        selected = st.selectbox("📋 Select Query:", list(queries_dict.keys()),
                               key=f"query_{list(queries_dict.keys())[0]}")
        
        st.markdown("**📝 SQL Query:**")
        st.code(queries_dict[selected], language='sql')

        col1, col2 = st.columns([1, 4])
        with col1:
            run_btn = st.button("▶️ Run Query", key=f"run_{selected}")
        
        if run_btn:
            with st.spinner("⏳ Running query..."):
                try:
                    result = run_query(queries_dict[selected])
                    st.success(f"✅ Query returned {len(result)} rows")
                    st.dataframe(result, use_container_width=True)

                    # download button
                    st.download_button(
                        label="📥 Download Result as CSV",
                        data=result.to_csv(index=False),
                        file_name=f"query_result.csv",
                        mime="text/csv"
                    )

                    # auto chart
                    if len(result.columns) >= 2 and len(result) > 1:
                        numeric_cols = result.select_dtypes(include='number').columns.tolist()
                        text_cols = result.select_dtypes(include='object').columns.tolist()
                        if numeric_cols and text_cols:
                            fig = px.bar(result.head(20),
                                        x=numeric_cols[0],
                                        y=text_cols[0],
                                        orientation='h',
                                        color=numeric_cols[0],
                                        color_continuous_scale='Blues',
                                        template='plotly_dark',
                                        title=f'📊 {selected}')
                            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',
                                            plot_bgcolor='rgba(0,0,0,0)')
                            st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"❌ Query error: {str(e)}")

    with tab1:
        st.markdown("### 🔵 Basic SQL Queries")
        display_query_tab(basic_queries)

    with tab2:
        st.markdown("### 🟡 Intermediate SQL Queries")
        display_query_tab(intermediate_queries)

    with tab3:
        st.markdown("### 🔴 Advanced SQL Queries")
        display_query_tab(advanced_queries)