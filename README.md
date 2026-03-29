# 🎓 Student Performance Analytics Dashboard

A data-driven web dashboard that helps educators and students identify academic patterns, flag at-risk students early, and understand performance trends — built with **Python, Streamlit, Plotly, and Scikit-learn**.

---

## 📌 Problem Statement

In most academic institutions, students only receive feedback *after* exams — by which point it may be too late to intervene. There is no simple, visual tool for teachers to monitor ongoing performance, identify weak subjects across a batch, or cluster students by learning profiles.

This project solves that by turning raw marks/attendance data into actionable insights through an interactive dashboard.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📊 KPI Summary | Total students, class average, at-risk count, pass rate, attendance |
| 📈 Score Distribution | Histogram + grade breakdown (A/B/C/D/F) |
| 🔥 Subject Heatmap | Correlation between subjects and attendance |
| 📉 At-Risk Detection | Flags students failing any subject below threshold |
| 🤖 K-Means Clustering | Auto-groups students into High / Average / At-Risk tiers |
| 🕸️ Radar Chart | Visual strength/weakness profile per cluster |
| 🔍 Search & Filter | Search any student by name or roll number |
| ⬇️ Export | Download filtered results as CSV |

---

## 🛠️ Tech Stack

- **Frontend/UI** — Streamlit
- **Data Processing** — Pandas, NumPy
- **Visualization** — Plotly Express & Graph Objects
- **Machine Learning** — Scikit-learn (K-Means, StandardScaler)
- **Version Control** — Git + GitHub

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.9+
- pip

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/student-performance-dashboard.git
cd student-performance-dashboard

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the dashboard
streamlit run app.py
```

The app will open at **http://localhost:8501**

---

## 📂 Project Structure

```
student-performance-dashboard/
│
├── app.py                    # Main Streamlit application
├── generate_sample_data.py   # Script to generate test CSV
├── requirements.txt          # Python dependencies
├── README.md                 # This file
│
└── data/
    └── sample_students.csv   # Sample dataset (60 students)
```

---

## 📋 How to Use

### Option A — Use Sample Data
1. Run the app: `streamlit run app.py`
2. In the sidebar, check **"Use sample dataset"**
3. Explore all 5 tabs

### Option B — Upload Your Own Data
Your CSV/Excel file should have this structure:

| Name | Roll_No | Mathematics | Physics | English | Attendance_% |
|------|---------|-------------|---------|---------|--------------|
| Student_001 | 22BCE1001 | 78 | 65 | 80 | 85 |

- Subject columns can be any names (detected automatically)
- `Attendance_%` column is optional but recommended
- Minimum required: at least 2 subject columns + Name

---

## 🎛️ Configurable Settings (Sidebar)

| Setting | Description | Default |
|---|---|---|
| Number of Clusters | K-Means groups (2–5) | 3 |
| Pass Mark Threshold | Minimum marks to pass | 40 |

---

## 📸 Dashboard Tabs

1. **Overview** — Distribution, grade pie chart, attendance vs performance scatter
2. **Subject Analysis** — Per-subject averages, fail rates, correlation heatmap
3. **Clustering** — Tier breakdown, radar profiles, group comparison
4. **At-Risk Students** — Expandable cards for each flagged student
5. **Data Table** — Full searchable/downloadable record table

---

## 🧠 ML Approach

- **Algorithm:** K-Means Clustering (unsupervised)
- **Features:** All subject scores + Attendance %
- **Preprocessing:** StandardScaler (zero mean, unit variance)
- **Cluster labels** are auto-ranked by average score → High / Average / At-Risk

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 👤 Author

**[Your Name]**  
VIT Bhopal University  
Course: Data Science & Machine Learning  
Academic Year: 2024–25
