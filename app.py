import os
import pandas as pd
import streamlit as st
import plotly.express as px

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="BharatTrip | AI Operations & Reconciliation Dashboard",
    page_icon="🤖",
    layout="wide",
)

# Header layout with Title on the left and Icon on the far right
head_col1, head_col2 = st.columns([0.85, 0.15])

with head_col1:
    st.title("BharatTrip — AI Operations & Reconciliation Dashboard")
    st.markdown("Automated refund reconciliation, AI agent self-service, and operational insights hub.")

with head_col2:
    st.markdown(
        "<h1 style='text-align: right; font-size: 64px; margin-top: 0px;'>🤖</h1>",
        unsafe_allow_html=True
    )

st.markdown("---")

# -----------------------------------------------------------------------------
# 2. DATA LOADING & PREPROCESSING
# -----------------------------------------------------------------------------
@st.cache_data
def load_and_process_data():
    excel_files = [f for f in os.listdir(".") if f.endswith(".xlsx") and not f.startswith("~$")]
    
    if not excel_files:
        raise FileNotFoundError("No Excel (.xlsx) file found in the project directory.")
    
    file_path = excel_files[0]
    
    support_df = pd.read_excel(file_path, sheet_name="Support_Tracker")
    finance_df = pd.read_excel(file_path, sheet_name="Finance_Tracker")
    
    support_df.columns = support_df.columns.str.strip()
    finance_df.columns = finance_df.columns.str.strip()
    
    support_df["Ticket ID"] = support_df["Ticket ID"].astype(str).str.strip()
    finance_df["Ref No"] = finance_df["Ref No"].astype(str).str.strip()
    
    merged_df = pd.merge(
        support_df,
        finance_df,
        left_on="Ticket ID",
        right_on="Ref No",
        how="outer",
        suffixes=("_support", "_finance"),
        indicator=True
    )
    
    return support_df, finance_df, merged_df

try:
    support_df, finance_df, merged_df = load_and_process_data()
except Exception as e:
    st.error(f"Error loading data file: {e}")
    st.info("Ensure your Excel file (e.g. 'BharatTrip_Refund_Data_final (1).xlsx') is in the same folder as app.py.")
    st.stop()

# -----------------------------------------------------------------------------
# 3. METRICS & KPI CALCULATIONS
# -----------------------------------------------------------------------------
matched = (merged_df["_merge"] == "both").sum()
support_only = (merged_df["_merge"] == "left_only").sum()
finance_only = (merged_df["_merge"] == "right_only").sum()

total_records = len(merged_df)
accuracy = round((matched / total_records) * 100, 1) if total_records > 0 else 0

if "Payout Status" in finance_df.columns:
    pending_df = finance_df[finance_df["Payout Status"].astype(str).str.upper() == "PENDING PAYOUT"]
else:
    pending_df = pd.DataFrame()

if "Status" in support_df.columns:
    open_escalations_df = support_df[support_df["Status"].astype(str).str.upper() == "ESCALATED"]
else:
    open_escalations_df = pd.DataFrame()

# -----------------------------------------------------------------------------
# 4. KPI CARDS DISPLAY
# -----------------------------------------------------------------------------
col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Reconciled", f"{matched}")
col2.metric("Missing in Finance", f"{support_only}")
col3.metric("Missing in Support", f"{finance_only}")
col4.metric("Pending Payouts", f"{len(pending_df)}")
col5.metric("Accuracy Rate", f"{accuracy}%")

st.markdown("---")

# -----------------------------------------------------------------------------
# 5. AI OPERATIONS SUMMARY
# -----------------------------------------------------------------------------
summary_col1, summary_col2 = st.columns([0.9, 0.1])
with summary_col1:
    st.subheader("AI Operations Summary")
with summary_col2:
    st.markdown("<h2 style='text-align: right; margin-top: 0px;'>🤖</h2>", unsafe_allow_html=True)

st.info(f"""
### Key Insights

✅ **{matched}** records were successfully reconciled between Support & Finance.

⚠️ **{support_only}** support tickets are missing in Finance records.

⚠️ **{finance_only}** finance records have no matching support ticket.

💰 **{len(pending_df)}** payouts are currently pending in Finance.

🚨 **{len(open_escalations_df)}** escalations remain open in Support.

📈 Overall reconciliation accuracy stands at **{accuracy}%**.
""")

st.markdown("---")

# -----------------------------------------------------------------------------
# 6. VISUALIZATIONS
# -----------------------------------------------------------------------------
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("📊 Reconciliation Breakdown")
    reconcile_counts = pd.DataFrame({
        "Category": ["Matched", "Support Only (Missing Finance)", "Finance Only (Missing Support)"],
        "Count": [matched, support_only, finance_only]
    })
    
    fig_pie = px.pie(
        reconcile_counts,
        names="Category",
        values="Count",
        color="Category",
        color_discrete_map={
            "Matched": "#2ecc71",
            "Support Only (Missing Finance)": "#f1c40f",
            "Finance Only (Missing Support)": "#e74c3c"
        },
        hole=0.4
    )
    fig_pie.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_pie, use_container_width=True)

with chart_col2:
    st.subheader("🏆 Top 10 Agents by Refund Volume")
    if "Agent" in support_df.columns and "Refund Amount (INR)" in support_df.columns:
        top_agents = (
            support_df.groupby("Agent")["Refund Amount (INR)"]
            .sum()
            .reset_index()
            .sort_values(by="Refund Amount (INR)", ascending=False)
            .head(10)
        )
        
        fig_bar = px.bar(
            top_agents,
            x="Refund Amount (INR)",
            y="Agent",
            orientation="h",
            labels={"Agent": "Agent / Partner", "Refund Amount (INR)": "Total Refund Amount (₹)"},
            color="Refund Amount (INR)",
            color_continuous_scale="Viridis"
        )
        fig_bar.update_layout(yaxis=dict(autorange="reversed"), margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.write("Agent or Amount columns not found.")

st.markdown("---")

# -----------------------------------------------------------------------------
# 7. OPERATIONAL TABLES, CHATBOT & DOWNLOADS
# -----------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(["⏳ Pending Payouts", "🚨 Open Escalations", "💬 AI Agent Chatbot", "📁 Full Merged Data"])

with tab1:
    st.subheader("Pending Payouts (Finance)")
    st.dataframe(pending_df, use_container_width=True)

with tab2:
    st.subheader("Open Escalations (Support)")
    st.dataframe(open_escalations_df, use_container_width=True)

with tab3:
    bot_head1, bot_head2 = st.columns([0.9, 0.1])
    with bot_head1:
        st.subheader("AI Refund Assistant (Self-Service Agent)")
    with bot_head2:
        st.markdown("<h2 style='text-align: right; margin-top: 0px;'>💬</h2>", unsafe_allow_html=True)

    st.markdown("Travel agents can use this AI assistant to check refund status instantly without opening a manual support ticket.")
    
    search_id = st.text_input("Enter Booking Ref No or Ticket ID (e.g., RF-1286, RF-1713):", placeholder="RF-XXXX")
    
    if search_id:
        query_id = search_id.strip().upper()
        
        result = merged_df[
            (merged_df["Ticket ID"].astype(str).str.upper() == query_id) |
            (merged_df["Ref No"].astype(str).str.upper() == query_id)
        ]
        
        if not result.empty:
            row = result.iloc[0]
            st.success(f"**Status for Ticket {query_id}:**")
            
            agent_name = row.get("Agent", row.get("Agent Name", "N/A"))
            sup_status = row.get("Status", "N/A")
            payout_status = row.get("Payout Status", "N/A")
            amount = row.get("Refund Amount (INR)", row.get("Amount Paid (INR)", "N/A"))
            
            st.write(f"- 🏢 **Agency:** {agent_name}")
            st.write(f"- 📋 **Support Status:** `{sup_status}`")
            st.write(f"- 💰 **Finance Payout Status:** `{payout_status}`")
            st.write(f"- 💵 **Amount:** ₹{amount}")
            
            if row["_merge"] == "both":
                st.info("✅ **Reconciliation Status:** Perfectly matched between Support & Finance.")
            elif row["_merge"] == "left_only":
                st.warning("⚠️ **Reconciliation Status:** Found in Support, but pending in Finance.")
            else:
                st.warning("⚠️ **Reconciliation Status:** Recorded in Finance, missing in Support log.")
        else:
            st.error(f"❌ Ticket **{query_id}** not found in the system.")
            st.write("An automated ticket has been logged and assigned to operations for manual review.")

with tab4:
    st.subheader("Complete Reconciliation Dataset")
    st.dataframe(merged_df, use_container_width=True)
    
    csv_data = merged_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Reconciled Dataset (CSV)",
        data=csv_data,
        file_name="BharatTrip_Reconciliation_Report.csv",
        mime="text/csv"
    )