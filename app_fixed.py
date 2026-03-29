import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import io

st.set_page_config(page_title="Student Performance Dashboard", layout="wide", page_icon="🎓")

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem; border-radius: 10px; color: white; text-align: center;
    }
    .risk-high   { background-color: #ff4b4b22; border-left: 4px solid #ff4b4b; padding: 8px; border-radius: 4px; }
    .risk-medium { background-color: #ffa50022; border-left: 4px solid #ffa500; padding: 8px; border-radius: 4px; }
    .risk-low    { background-color: #00c85322; border-left: 4px solid #00c853; padding: 8px; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ─── Sample Data Generator ────────────────────────────────────────────────────
def generate_sample_data():
    np.random.seed(42)
    n = 60
    names = [f"Student_{i+1:03d}" for i in range(n)]
    data = {
        "Name": names,
        "Roll_No": [f"22BCE{1000+i}" for i in range(n)],
        "Mathematics":  np.clip(np.random.normal(68, 18, n), 0, 100).astype(int),
        "Physics":      np.clip(np.random.normal(65, 16, n), 0, 100).astype(int),
        "Chemistry":    np.clip(np.random.normal(70, 14, n), 0, 100).astype(int),
        "English":      np.clip(np.random.normal(75, 12, n), 0, 100).astype(int),
        "Programming":  np.clip(np.random.normal(72, 20, n), 0, 100).astype(int),
        "Attendance_%": np.clip(np.random.normal(78, 15, n), 40, 100).astype(int),
    }
    return pd.DataFrame(data)

# ─── Load Data ────────────────────────────────────────────────────────────────
st.title("🎓 Student Performance Analytics Dashboard")
st.markdown("_Identify trends, spot at-risk students, and drive early intervention_")
st.divider()

with st.sidebar:
    st.header("📂 Data Input")
    uploaded = st.file_uploader("Upload CSV / Excel", type=["csv", "xlsx"])
    use_sample = st.checkbox("Use sample dataset", value=True)
    st.divider()
    st.header("⚙️ Settings")
    n_clusters = st.slider("Number of clusters (K-Means)", 2, 5, 3)
    pass_mark  = st.slider("Pass mark threshold", 30, 60, 40)

if uploaded:
    df = pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
    st.sidebar.success(f"Loaded {len(df)} records")
elif use_sample:
    df = generate_sample_data()
    st.sidebar.info("Using generated sample data (60 students)")
else:
    st.warning("Please upload a file or enable sample data.")
    st.stop()

# ─── Preprocessing ────────────────────────────────────────────────────────────
subject_cols = [c for c in df.columns if c not in ["Name","Roll_No","Attendance_%"]]
df["Average"]  = df[subject_cols].mean(axis=1).round(2)
df["Grade"]    = pd.cut(df["Average"],
                        bins=[0,40,55,70,85,100],
                        labels=["F","D","C","B","A"])
df["Status"]   = np.where(df[subject_cols].min(axis=1) < pass_mark, "At-Risk", "Pass")

# K-Means clustering
# FIX 1: Use only numeric feature columns for fillna mean (avoids mixed-type error)
features = df[subject_cols + ["Attendance_%"]].fillna(df[subject_cols + ["Attendance_%"]].mean())
scaler   = StandardScaler()
scaled   = scaler.fit_transform(features)
km       = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
df["Cluster"] = km.fit_predict(scaled)
cluster_avg   = df.groupby("Cluster")["Average"].mean()
rank_map      = {c: r for r, c in enumerate(cluster_avg.sort_values(ascending=False).index)}
tier_labels   = {0: "🟢 High Performer", 1: "🟡 Average", 2: "🔴 At Risk"}
df["Tier"]    = df["Cluster"].map(rank_map).map(
    lambda x: tier_labels.get(x, f"Group {x+1}"))

# ─── KPI Row ──────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("👥 Total Students", len(df))
k2.metric("📊 Class Average",  f"{df['Average'].mean():.1f}%")
k3.metric("⚠️  At-Risk",        (df["Status"]=="At-Risk").sum())
k4.metric("✅ Pass Rate",       f"{(df['Status']=='Pass').mean()*100:.0f}%")
k5.metric("📅 Avg Attendance",  f"{df['Attendance_%'].mean():.0f}%")
st.divider()

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📈 Overview", "📚 Subject Analysis", "🔬 Clustering", "⚠️ At-Risk Students", "📋 Data Table"])

# ── Tab 1: Overview ───────────────────────────────────────────────────────────
with tab1:
    col1, col2 = st.columns(2)

    with col1:
        fig = px.histogram(df, x="Average", nbins=20, color="Grade",
                           title="Score Distribution by Grade",
                           color_discrete_sequence=px.colors.qualitative.Set2)
        fig.add_vline(x=pass_mark, line_dash="dash", line_color="red",
                      annotation_text=f"Pass Mark ({pass_mark})")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        grade_counts = df["Grade"].value_counts().reset_index()
        fig2 = px.pie(grade_counts, values="count", names="Grade",
                      title="Grade Distribution",
                      color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig2, use_container_width=True)

    # FIX 2: Changed trendline from "ols" to "lowess" (no statsmodels needed)
    fig3 = px.scatter(df, x="Attendance_%", y="Average", color="Tier",
                      hover_data=["Name","Grade"],
                      title="Attendance vs Academic Performance",
                      trendline="lowess",
                      color_discrete_map={
                          "🟢 High Performer": "#00c853",
                          "🟡 Average":        "#ffa500",
                          "🔴 At Risk":        "#ff4b4b"})
    st.plotly_chart(fig3, use_container_width=True)

# ── Tab 2: Subject Analysis ────────────────────────────────────────────────────
with tab2:
    col1, col2 = st.columns(2)
    with col1:
        subj_means = df[subject_cols].mean().reset_index()
        subj_means.columns = ["Subject", "Average"]
        fig = px.bar(subj_means.sort_values("Average"), x="Average", y="Subject",
                     orientation="h", title="Average Score per Subject",
                     color="Average", color_continuous_scale="RdYlGn")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        subj_fail = ((df[subject_cols] < pass_mark).sum() / len(df) * 100).reset_index()
        subj_fail.columns = ["Subject", "Fail_%"]
        fig2 = px.bar(subj_fail.sort_values("Fail_%", ascending=False),
                      x="Subject", y="Fail_%",
                      title=f"% Students Below Pass Mark ({pass_mark}) per Subject",
                      color="Fail_%", color_continuous_scale="Reds")
        st.plotly_chart(fig2, use_container_width=True)

    # Correlation heatmap
    corr = df[subject_cols + ["Attendance_%","Average"]].corr()
    fig3 = px.imshow(corr, text_auto=True, aspect="auto",
                     title="Correlation Heatmap — Subjects & Attendance",
                     color_continuous_scale="RdBu_r")
    st.plotly_chart(fig3, use_container_width=True)

# ── Tab 3: Clustering ──────────────────────────────────────────────────────────
with tab3:
    st.subheader(f"K-Means Clustering (k={n_clusters})")
    col1, col2 = st.columns(2)

    with col1:
        tier_counts = df["Tier"].value_counts().reset_index()
        fig = px.pie(tier_counts, values="count", names="Tier",
                     title="Student Distribution by Tier",
                     color_discrete_sequence=["#00c853","#ffa500","#ff4b4b","#2196f3","#9c27b0"])
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        tier_stats = df.groupby("Tier")[subject_cols + ["Average","Attendance_%"]].mean().round(1)
        fig2 = px.bar(tier_stats.reset_index().melt(id_vars="Tier"),
                      x="variable", y="value", color="Tier", barmode="group",
                      title="Average Scores by Tier & Subject")
        st.plotly_chart(fig2, use_container_width=True)

    # Radar chart for cluster profiles
    categories = subject_cols + ["Attendance_%"]
    fig3 = go.Figure()
    colors = ["#00c853","#ffa500","#ff4b4b","#2196f3","#9c27b0"]
    for i, (tier, row) in enumerate(tier_stats[categories].iterrows()):
        fig3.add_trace(go.Scatterpolar(
            r=row.values.tolist() + [row.values[0]],
            theta=categories + [categories[0]],
            fill="toself", name=tier,
            line_color=colors[i % len(colors)]))
    fig3.update_layout(title="Cluster Radar Profile — Strengths & Weaknesses",
                       polar=dict(radialaxis=dict(range=[0, 100])))
    st.plotly_chart(fig3, use_container_width=True)

# ── Tab 4: At-Risk ─────────────────────────────────────────────────────────────
with tab4:
    at_risk = df[df["Status"] == "At-Risk"].sort_values("Average")
    st.subheader(f"⚠️ {len(at_risk)} Students Flagged as At-Risk")

    if len(at_risk) == 0:
        st.success("No at-risk students found! 🎉")
    else:
        for _, row in at_risk.iterrows():
            weak = [s for s in subject_cols if row[s] < pass_mark]
            with st.expander(f"🔴 {row['Name']} — Avg: {row['Average']:.1f}% | Attendance: {row['Attendance_%']}%"):
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown(f"**Roll No:** {row['Roll_No']}")
                    st.markdown(f"**Grade:** {row['Grade']}")
                    st.markdown(f"**Weak Subjects:** {', '.join(weak) if weak else 'None'}")
                with c2:
                    scores = pd.DataFrame({"Subject": subject_cols,
                                           "Score": [row[s] for s in subject_cols]})
                    fig = px.bar(scores, x="Subject", y="Score",
                                 color="Score", color_continuous_scale="RdYlGn",
                                 range_color=[0, 100], height=200)
                    fig.add_hline(y=pass_mark, line_dash="dash", line_color="red")
                    fig.update_layout(margin=dict(t=10, b=10), showlegend=False)
                    st.plotly_chart(fig, use_container_width=True)

# ── Tab 5: Data Table ──────────────────────────────────────────────────────────
with tab5:
    st.subheader("📋 Full Student Records")
    search = st.text_input("🔍 Search by name or roll number")
    display_df = df[df["Name"].str.contains(search, case=False) |
                    df["Roll_No"].str.contains(search, case=False)] if search else df

    # FIX 3: Removed vmin and vmax (not supported reliably in newer pandas + Streamlit)
    st.dataframe(display_df.style.background_gradient(
        subset=subject_cols, cmap="RdYlGn"),
        use_container_width=True, hide_index=True)

    csv = display_df.to_csv(index=False)
    st.download_button("⬇️ Download CSV", csv, "student_data.csv", "text/csv")

st.divider()
st.caption("Student Performance Analytics Dashboard — Built with Streamlit, Plotly & Scikit-learn")
