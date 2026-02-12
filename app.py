"""
Partner Product Intelligence Dashboard
Streamlit app for exploring merchant frustrations and partner opportunities
With AI-powered scoring, Safe to Build indicators, and Export functionality
"""

import streamlit as st
import pandas as pd
import json
import os
from pathlib import Path
from datetime import datetime
import base64

st.set_page_config(
    page_title="Partner Product Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header { font-size: 2.5rem; font-weight: 700; background: linear-gradient(90deg, #5E4AE3 0%, #7B68EE 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem; }
    .sub-header { font-size: 1.1rem; color: #666; margin-bottom: 2rem; }
    .score-badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-weight: bold; font-size: 0.9rem; }
    .score-high { background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: white; }
    .score-medium { background: linear-gradient(135deg, #ffc107 0%, #fd7e14 100%); color: black; }
    .score-low { background: linear-gradient(135deg, #6c757d 0%, #adb5bd 100%); color: white; }
    .safe-badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.85rem; margin-left: 8px; }
    .safe-yes { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
    .safe-no { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
    .tag { display: inline-block; background: #374151; padding: 3px 10px; border-radius: 4px; font-size: 0.8rem; margin-right: 6px; margin-bottom: 4px; }
    .product-tag { background: #667eea; color: white; }
    .keyword-tag { background: #17a2b8; color: white; }
    .opp-type-tag { background: #6f42c1; color: white; }
    .roadmap-warning { background: #fff3cd; border: 1px solid #ffc107; border-radius: 8px; padding: 12px; margin-top: 10px; color: #856404; }
    .priority-high { color: #28a745; font-weight: bold; }
    .priority-medium { color: #ffc107; font-weight: bold; }
    .priority-low { color: #6c757d; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    enriched_path = Path(__file__).parent / 'data' / 'enriched_feedback.json'
    basic_path = Path(__file__).parent / 'data' / 'all_feedback_latest.json'
    if enriched_path.exists():
        with open(enriched_path, 'r') as f: return json.load(f), True
    elif basic_path.exists():
        with open(basic_path, 'r') as f: return json.load(f), False
    return {'feedback': [], 'by_product_area': {}, 'by_category': {}, 'unique_records': 0}, False


def get_score_class(score):
    if score >= 75: return "score-high"
    elif score >= 50: return "score-medium"
    return "score-low"


def export_to_csv(df, filename="partner_opportunities"):
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return f'<a href="data:file/csv;base64,{b64}" download="{filename}_{timestamp}.csv">📥 Download CSV</a>'


def export_to_json(data, filename="partner_opportunities"):
    json_str = json.dumps(data, indent=2)
    b64 = base64.b64encode(json_str.encode()).decode()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return f'<a href="data:file/json;base64,{b64}" download="{filename}_{timestamp}.json">📥 Download JSON</a>'


def main():
    st.markdown('<p class="main-header">🎯 Partner Product Intelligence</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">From Merchant Frustrations to Partner Opportunities • AI-Powered Analysis</p>', unsafe_allow_html=True)
    
    data, is_enriched = load_data()
    all_feedback = data.get('feedback', [])
    analysis = data.get('analysis', {})
    
    if not all_feedback:
        st.warning("No data loaded yet. Please import Salesforce reports first.")
        st.code("python scripts/import_all_reports.py")
        return
    
    df = pd.DataFrame(all_feedback)
    
    st.sidebar.header("🔍 Filters")
    product_areas = ["All"] + sorted([a for a in df["product_area_primary"].unique() if a])
    selected_area = st.sidebar.selectbox("Product Area", product_areas)
    
    if is_enriched and 'priority' in df.columns:
        selected_priority = st.sidebar.selectbox("Priority", ["All", "High", "Medium", "Low"])
    else:
        selected_priority = "All"
    
    if is_enriched and 'safe_to_build' in df.columns:
        selected_safe = st.sidebar.selectbox("Safe to Build", ["All", "✅ Safe to Build", "⚠️ Roadmap Overlap"])
    else:
        selected_safe = "All"
    
    search_term = st.sidebar.text_input("🔎 Search", "")
    
    filtered_df = df.copy()
    if selected_area != "All":
        filtered_df = filtered_df[filtered_df["product_area_primary"] == selected_area]
    if selected_priority != "All" and 'priority' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["priority"] == selected_priority]
    if selected_safe == "✅ Safe to Build" and 'safe_to_build' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["safe_to_build"] == True]
    elif selected_safe == "⚠️ Roadmap Overlap" and 'safe_to_build' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["safe_to_build"] == False]
    if search_term:
        filtered_df = filtered_df[
            filtered_df["feedback"].str.lower().str.contains(search_term.lower(), na=False) |
            filtered_df["account_name"].str.lower().str.contains(search_term.lower(), na=False)
        ]
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1: st.metric("Total Feedback", len(filtered_df))
    with col2: st.metric("Unique Accounts", filtered_df["account_name"].nunique())
    with col3:
        if is_enriched and 'priority' in filtered_df.columns:
            st.metric("🔥 High Priority", len(filtered_df[filtered_df.get('priority', 'Low') == 'High']))
        else:
            st.metric("Product Gaps", len(filtered_df[filtered_df["feedback_category"] == "Product Gaps/Missing Feature"]))
    with col4:
        if is_enriched and 'safe_to_build' in filtered_df.columns:
            st.metric("✅ Safe to Build", len(filtered_df[filtered_df["safe_to_build"] == True]))
    with col5:
        if is_enriched and 'safe_to_build' in filtered_df.columns:
            st.metric("⚠️ Roadmap Overlap", len(filtered_df[filtered_df["safe_to_build"] == False]))
    
    st.divider()
    
    tab1, tab2, tab3, tab4 = st.tabs(["🏆 Top Opportunities", "📊 Overview", "💬 All Feedback", "📥 Export"])
    
    with tab1:
        st.subheader("🏆 Top Partner Opportunities")
        if is_enriched and 'opportunity_score' in filtered_df.columns:
            st.info("Showing top opportunities sorted by AI-calculated score. Filter by 'Safe to Build' to focus on non-conflicting opportunities.")
            top_df = filtered_df.nlargest(15, 'opportunity_score')
            for _, row in top_df.iterrows():
                score = row.get('opportunity_score', 50)
                safe = row.get('safe_to_build', True)
                score_class = get_score_class(score)
                safe_class = "safe-yes" if safe else "safe-no"
                safe_text = "✅ Safe" if safe else "⚠️ Conflict"
                priority = row.get('priority', 'Medium')
                
                st.markdown(f'<div style="margin-bottom: 5px;"><span class="score-badge {score_class}">{score}/100</span><span class="safe-badge {safe_class}">{safe_text}</span> <span class="priority-{priority.lower()}">{priority} Priority</span></div>', unsafe_allow_html=True)
                st.markdown(f"**{row.get('account_name', 'Unknown')}** - {row.get('product_area_primary', '')}")
                
                tags = f'<span class="tag product-tag">{row.get("product_area_primary", "N/A")}</span>'
                opp_types = row.get('opportunity_types', [])
                if isinstance(opp_types, list):
                    for ot in opp_types: tags += f'<span class="tag opp-type-tag">{ot}</span>'
                keywords = row.get('keywords', [])
                if isinstance(keywords, list):
                    for kw in keywords[:3]: tags += f'<span class="tag keyword-tag">{kw}</span>'
                st.markdown(tags, unsafe_allow_html=True)
                
                st.markdown(f"_{row.get('feedback', '')[:350]}..._")
                
                if not safe:
                    roadmap = row.get('roadmap_overlap', [])
                    if roadmap and isinstance(roadmap, list):
                        st.markdown(f'<div class="roadmap-warning">⚠️ <strong>Shopify is working on this:</strong> {roadmap[0].get("project", "Unknown")} (Status: {roadmap[0].get("status", "Unknown")}, ETA: {roadmap[0].get("eta", "TBD")})</div>', unsafe_allow_html=True)
                st.divider()
        else:
            st.info("Run AI analysis for scored opportunities: `python scripts/ai_analyzer.py`")
    
    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("By Product Area")
            st.bar_chart(filtered_df["product_area_primary"].value_counts().head(10))
        with col2:
            st.subheader("By Category")
            st.bar_chart(filtered_df["feedback_category"].replace('', 'Uncategorized').value_counts().head(10))
        
        if is_enriched and 'opportunity_score' in filtered_df.columns:
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Score Distribution")
                score_bins = pd.cut(filtered_df['opportunity_score'], bins=[0, 50, 75, 100], labels=['Low', 'Medium', 'High'])
                st.bar_chart(score_bins.value_counts())
            with col2:
                st.subheader("Opportunity Types")
                if 'opportunity_types' in filtered_df.columns:
                    all_types = []
                    for types in filtered_df['opportunity_types']:
                        if isinstance(types, list): all_types.extend(types)
                    st.bar_chart(pd.Series(all_types).value_counts())
    
    with tab3:
        st.subheader(f"All Feedback ({len(filtered_df)} items)")
        items_per_page = 15
        total_pages = max(1, (len(filtered_df) - 1) // items_per_page + 1)
        page = st.number_input("Page", min_value=1, max_value=total_pages, value=1)
        start_idx = (page - 1) * items_per_page
        
        for _, row in filtered_df.iloc[start_idx:start_idx + items_per_page].iterrows():
            score = row.get('opportunity_score', 50) if is_enriched else None
            safe = row.get('safe_to_build', True) if is_enriched else True
            title = f"**{row.get('account_name', 'Unknown')}** - {row.get('product_area_primary', 'N/A')}"
            if score: title += f" | Score: {score}/100"
            if not safe: title += " | ⚠️ Roadmap Overlap"
            with st.expander(title):
                st.write(row.get('feedback', ''))
                st.caption(f"Category: {row.get('feedback_category', 'N/A')} | Region: {row.get('region', 'N/A')}")
        st.write(f"Page {page} of {total_pages}")
    
    with tab4:
        st.subheader("📥 Export Data")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### Filtered Data")
            st.markdown(f"**{len(filtered_df)} records** with current filters")
            st.markdown(export_to_csv(filtered_df, "filtered_opportunities"), unsafe_allow_html=True)
            st.markdown(export_to_json(filtered_df.to_dict(orient='records'), "filtered_opportunities"), unsafe_allow_html=True)
        with col2:
            if is_enriched and 'opportunity_score' in df.columns:
                st.markdown("### Top Opportunities")
                top_n = st.selectbox("Number of top opportunities", [10, 25, 50, 100])
                safe_only = st.checkbox("Only Safe to Build", value=True)
                top_df = df.nlargest(top_n, 'opportunity_score')
                if safe_only: top_df = top_df[top_df['safe_to_build'] == True]
                st.markdown(f"**{len(top_df)} opportunities** ready to export")
                st.markdown(export_to_csv(top_df, f"top_{top_n}_opportunities"), unsafe_allow_html=True)
    
    st.sidebar.divider()
    st.sidebar.markdown(f"**Total Records:** {len(df)}")
    if is_enriched and analysis:
        st.sidebar.markdown(f"**High Priority:** {analysis.get('high_priority_count', 'N/A')}")
        st.sidebar.markdown(f"**Safe to Build:** {analysis.get('safe_to_build_count', 'N/A')}")
        st.sidebar.markdown(f"**Roadmap Overlap:** {analysis.get('roadmap_overlap_count', 'N/A')}")
    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()


if __name__ == "__main__":
    main()
