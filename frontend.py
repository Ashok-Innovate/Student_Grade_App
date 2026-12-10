import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8000/students/"

# Page Configuration
st.set_page_config(
    page_title="Student Grade Manager",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Rich UI Design
st.markdown("""
    <style>
    .main {
        background-color: #f8fafc;
    }
    .header-banner {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }
    .header-banner h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
    }
    .header-banner p {
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
        opacity: 0.9;
    }
    .grade-preview-box {
        background-color: #eff6ff;
        border-left: 5px solid #2563eb;
        padding: 1rem;
        border-radius: 8px;
        margin-top: 10px;
        margin-bottom: 15px;
    }
    .metric-card {
        background-color: white;
        padding: 1.2rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        text-align: center;
        border: 1px solid #e2e8f0;
    }
    </style>
""", unsafe_allow_html=True)

# Helper function for real-time UI preview
def preview_grade(mark: float) -> tuple[str, str]:
    if 91 <= mark <= 100:
        return "A+", "#16a34a"  # Green
    elif 81 <= mark < 91:
        return "A", "#2563eb"   # Blue
    elif 76 <= mark < 81:
        return "B+", "#0891b2"  # Cyan
    elif 71 <= mark < 76:
        return "B", "#d97706"   # Amber
    elif 51 <= mark < 71:
        return "C", "#ea580c"   # Orange
    else:
        return "D", "#dc2626"   # Red

# --- HEADER SECTION ---
st.markdown("""
    <div class="header-banner">
        <h1>🎓 Student Grade Manager</h1>
        <p>Automated Academic Performance & Grading Portal for Teachers</p>
    </div>
""", unsafe_allow_html=True)

# Layout: Left Column (Form) | Right Column (Dashboard & Records)
col_form, col_data = st.columns([1, 2], gap="large")

# --- LEFT COLUMN: CAPTURE & STORE ---
with col_form:
    st.subheader("📝 Enter Student Details")
    with st.container(border=True):
        student_name = st.text_input("Student Full Name", placeholder="e.g., Rahul Sharma")
        student_mark = st.number_input(
            "Enter Mark (0 - 100)",
            min_value=0.0,
            max_value=100.0,
            value=85.0,
            step=1.0
        )

        # Auto-calculated Grade Display (Read-only preview)
        auto_grade, badge_color = preview_grade(student_mark)
        st.text_input("Auto-Assigned Grade", value=auto_grade, disabled=True)

        st.markdown(f"""
            <div class="grade-preview-box">
                <strong>Live Grade Status:</strong> 
                <span style="color:{badge_color}; font-size: 1.3rem; font-weight: bold; margin-left: 8px;">
                    {auto_grade}
                </span>
            </div>
        """, unsafe_allow_html=True)

        if st.button("💾 Save Student Record", type="primary", use_container_width=True):
            if not student_name.strip():
                st.error("⚠️ Please enter the student's name.")
            else:
                try:
                    response = requests.post(
                        API_URL,
                        json={"name": student_name.strip(), "mark": student_mark}
                    )
                    if response.status_code == 200:
                        st.success(f"✅ Saved {student_name} (Grade: {auto_grade})")
                        st.rerun()
                    else:
                        st.error(f"❌ Error saving record: {response.text}")
                except requests.exceptions.ConnectionError:
                    st.error("🔌 Cannot connect to FastAPI backend. Make sure `backend.py` is running!")

    # Grading Scale Reference Card
    with st.expander("📊 View Grading Criteria"):
        st.markdown("""
        | Mark Range | Grade |
        | :--- | :---: |
        | **91 – 100** | **A+** |
        | **81 – 90** | **A** |
        | **76 – 80** | **B+** |
        | **71 – 75** | **B** |
        | **51 – 70** | **C** |
        | **0 – 50** | **D** |
        """)

# --- RIGHT COLUMN: STORED RECORDS & ANALYTICS ---
with col_data:
    st.subheader("📋 Student Grade Records")
    try:
        res = requests.get(API_URL)
        if res.status_code == 200:
            students = res.json()

            if students:
                df = pd.DataFrame(students)

                # KPI Summary Metrics
                m1, m2, m3 = st.columns(3)
                with m1:
                    st.markdown(f"""
                        <div class="metric-card">
                            <div style="color:#64748b; font-size:0.9rem;">Total Students</div>
                            <div style="font-size:1.8rem; font-weight:bold; color:#1e293b;">{len(df)}</div>
                        </div>
                    """, unsafe_allow_html=True)
                with m2:
                    avg_mark = round(df["mark"].mean(), 1)
                    st.markdown(f"""
                        <div class="metric-card">
                            <div style="color:#64748b; font-size:0.9rem;">Class Average</div>
                            <div style="font-size:1.8rem; font-weight:bold; color:#2563eb;">{avg_mark}%</div>
                        </div>
                    """, unsafe_allow_html=True)
                with m3:
                    top_mark = df["mark"].max()
                    st.markdown(f"""
                        <div class="metric-card">
                            <div style="color:#64748b; font-size:0.9rem;">Highest Mark</div>
                            <div style="font-size:1.8rem; font-weight:bold; color:#16a34a;">{top_mark}</div>
                        </div>
                    """, unsafe_allow_html=True)

                st.write("")

                # Display Dataframe cleanly
                display_df = df[["id", "name", "mark", "grade"]].rename(
                    columns={"id": "ID", "name": "Student Name", "mark": "Mark", "grade": "Grade"}
                )
                st.dataframe(display_df, use_container_width=True, hide_index=True)

                # Export & Delete Controls
                c_dl, c_del = st.columns([1, 1])
                with c_dl:
                    csv = display_df.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        label="📥 Download Grades as CSV",
                        data=csv,
                        file_name="student_grades.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                with c_del:
                    with st.popover("🗑️ Delete a Record", use_container_width=True):
                        del_id = st.selectbox(
                            "Select Student ID to Delete",
                            options=df["id"].tolist(),
                            format_func=lambda x: f"ID {x} - {df[df['id']==x]['name'].values[0]}"
                        )
                        if st.button("Confirm Delete", type="primary"):
                            del_res = requests.delete(f"{API_URL}{del_id}")
                            if del_res.status_code == 200:
                                st.success("Deleted!")
                                st.rerun()
            else:
                st.info("No student records found yet. Use the form on the left to add your first student!")
    except requests.exceptions.ConnectionError:
        st.warning("⚠️ Backend server is offline. Start FastAPI in your Command Prompt first.")