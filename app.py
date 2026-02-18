import streamlit as st
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

from traits import TRAITS
from career_profiles import career_profiles
from matching_engine import calculate_similarity
from career_info import career_info
import re
from db import create_table, insert_users
create_table()  # auto create table when app starts


# ==========================
# SESSION STATE SETUP
# ==========================
if "page" not in st.session_state:
    st.session_state.page = "home"

if "recommendations" not in st.session_state:
    st.session_state.recommendations = []

if "user_profile" not in st.session_state:
    st.session_state.user_profile = {trait: 0 for trait in TRAITS}

if "name" not in st.session_state:
    st.session_state.name = ""

if "mobile" not in st.session_state:
    st.session_state.mobile = ""

if "email" not in st.session_state:
    st.session_state.email = ""

# ==========================
# STREAMLIT PAGE CONFIG
# ==========================
st.set_page_config(page_title="AI Career Recommendation", layout="centered")

# ==========================
# CSS / HERO SECTION
# ==========================
st.markdown("""
<style>
.hero-container {
    text-align: center;
    padding-top: 80px;
    padding-bottom: 40px;
}
.hero-title {
    font-size: 48px;
    font-weight: 700;
}
.hero-highlight {
    color: #f39c12;
}
.hero-desc {
    font-size: 20px;
    margin-top: 20px;
    margin-bottom: 40px;
    color: #444;
    font-weight: 400;
}
.form-card {
    background-color: #1E1E1E;
    padding: 30px;
    border-radius: 15px;
    width: 60%;
    margin: auto;
    box-shadow: 0px 10px 25px rgba(0,0,0,0.5);
}
.stTextInput>div>div>input {
    background-color: #2a2a2a;
    color: white;
}
.stButton > button {
    background-color: #f39c12;
    color: white;
    font-size: 18px;
    border-radius: 25px;
    height: 3em;
    width: 100%;
}

</style>
""", unsafe_allow_html=True)

# ==========================
# HOME PAGE
# ==========================
if st.session_state.page == "home":
    st.markdown('<div class="hero-container">', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">Discover Your <span class="hero-highlight">Dream Career</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-desc">Answer a few questions about your interests, strengths, and goals — and let AI reveal the career paths made for you.</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    
    st.markdown("""
<div class="form-card">
    <h3 style="color:white; text-align:center; margin:0;">
        AI-Powered Career Insights
    </h3>
</div>
""", unsafe_allow_html=True)

    st.subheader("👤 Enter Your Details")
    

    name = st.text_input("Full Name", key="name_input")
    mobile = st.text_input("Mobile Number", key="mobile_input")
    email = st.text_input("Email ID", key="email_input")
    
    if st.button("Start Your Journey →", key="start_quiz"):
        # ✅ Check empty fields first
     if not name or not mobile or not email:
        st.warning("Please fill all details first.")

    # ✅ Email validation
     elif not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        st.warning("Enter valid email address")

    # ✅ Mobile validation
     elif not mobile.isdigit() or len(mobile) != 10:
        st.warning("Enter valid 10-digit mobile number")

    # ✅ If everything is correct
     else:
        st.session_state.name = name
        st.session_state.mobile = mobile
        st.session_state.email = email
        st.session_state.page = "quiz"
        st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# ==========================
# QUIZ PAGE
# ==========================
elif st.session_state.page == "quiz":
    st.title("📝 Career Assessment Quiz")
    st.write("Rate the following statements from 1 (Strongly Disagree) to 5 (Strongly Agree)")

    # Reset user profile
    st.session_state.user_profile = {trait: 0 for trait in TRAITS}

    # ==========================
    # QUIZ QUESTIONS → TRAITS
    # ==========================
    questions = [
        {"text": "I enjoy solving complex math problems", "traits": ["analytical_skill","math_strength"]},
        {"text": "I enjoy coding or working with technology", "traits": ["technical_interest"]},
        {"text": "I enjoy designing visual content", "traits": ["creativity","design_interest"]},
        {"text": "I enjoy helping people", "traits": ["empathy","communication"]},
        {"text": "I enjoy leading teams or organizing people", "traits": ["leadership","communication"]},
        {"text": "I enjoy business strategy or financial planning", "traits": ["business_interest","analytical_skill"]},
        {"text": "I enjoy conducting experiments", "traits": ["research_interest","problem_solving"]},
        {"text": "I enjoy studying human biology", "traits": ["biology_interest","research_interest"]},
        {"text": "I like analyzing data", "traits": ["analytical_skill","problem_solving"]},
        {"text": "I enjoy creating games, animations, or graphics", "traits": ["creativity","design_interest"]},
        {"text": "I enjoy problem solving and logical thinking", "traits": ["analytical_skill","problem_solving"]},
        {"text": "I enjoy presenting ideas or speaking in public", "traits": ["communication","leadership"]},
        {"text": "I enjoy learning about new technologies", "traits": ["technical_interest","research_interest"]},
        {"text": "I am interested in social sciences or psychology", "traits": ["empathy","research_interest"]},
        {"text": "I like organizing tasks or projects efficiently", "traits": ["leadership","problem_solving"]}
    ]

    # ==========================
    # GENERATE SLIDERS
    # ==========================
    for idx, q in enumerate(questions):
        val = st.slider(q["text"], 1, 5, key=f"q{idx+1}")
        for trait in q["traits"]:
            st.session_state.user_profile[trait] += val

    # ==========================
    # NAVIGATION BUTTONS
    # ==========================
    col1, col2 = st.columns(2)
    with col1:
        if st.button("⬅ Back", key="back_home"):
            st.session_state.page = "home"
            st.rerun()
    with col2:
        if st.button("🎯 Get Recommendation", key="get_recommendation"):
            results = calculate_similarity(st.session_state.user_profile, career_profiles)
            st.session_state.recommendations = results


            top_career = results[0][0]  # first recommended career

            insert_users(
                st.session_state.name,
                st.session_state.mobile,
                st.session_state.email,
                top_career
            )


            st.session_state.page = "result"
            






            st.rerun()

# ==========================
# RESULT PAGE
# ==========================
elif st.session_state.page == "result":
    st.title("🏆 Your Career Matches")

    if st.session_state.recommendations:
        for career, percent in st.session_state.recommendations:
            # Show career match
            st.success(f"{career} — {percent}% Match")

            # Show career info immediately below
            info = career_info.get(career, {})
            st.write(f"**Description:** {info.get('description','N/A')}")
            st.write(f"**Future Scope:** {info.get('future_scope','N/A')}")
            st.write(f"**Salary:** {info.get('salary','N/A')}")

            if info.get("career_path"):
                st.write("**Career Path:**")
                for step in info["career_path"]:
                    st.write(f"- {step}")

            if info.get("study_resources"):
                st.write("**Study Resources:**")
                for res in info["study_resources"]:
                    st.write(f"- {res}")

            if info.get("top_companies"):
                st.write("**Top Companies:**")
                st.write(", ".join(info["top_companies"]))

            st.markdown("---")  # Divider between careers


        # ==========================
        # PDF DOWNLOAD
        # ==========================
        if st.button("📄 Download Career Report", key="download_pdf"):
            pdf_path = "career_report.pdf"
            doc = SimpleDocTemplate(pdf_path)
            elements = []
            styles = getSampleStyleSheet()
            elements.append(Paragraph(f"Career Report", styles["Title"]))
            elements.append(Spacer(1, 0.2*inch))

            elements.append(Paragraph(f"<b>Name:</b> {st.session_state.name}", styles["Normal"]))
            elements.append(Paragraph(f"<b>Mobile:</b> {st.session_state.mobile}", styles["Normal"]))
            elements.append(Paragraph(f"<b>Email:</b> {st.session_state.email}", styles["Normal"]))
            elements.append(Paragraph(f"Generated On: {datetime.now().strftime('%d-%b-%Y %H:%M')}", styles["Normal"]))
            elements.append(Spacer(1, 0.3*inch))

            for career, percent in st.session_state.recommendations:
                elements.append(Paragraph(f"🏆 {career} — {percent}% Match", styles["Heading2"]))
                info = career_info.get(career, {})
                elements.append(Paragraph(f"<b>Description:</b> {info.get('description','N/A')}", styles["Normal"]))
                elements.append(Paragraph(f"<b>Future Scope:</b> {info.get('future_scope','N/A')}", styles["Normal"]))
                elements.append(Paragraph(f"<b>Salary:</b> {info.get('salary','N/A')}", styles["Normal"]))

                if info.get("career_path"):
                    elements.append(Paragraph("<b>Career Path:</b>", styles["Normal"]))
                    for step in info["career_path"]:
                        elements.append(Paragraph(f"- {step}", styles["Normal"]))

                if info.get("study_resources"):
                    elements.append(Paragraph("<b>Study Resources:</b>", styles["Normal"]))
                    for res in info["study_resources"]:
                        elements.append(Paragraph(f"- {res}", styles["Normal"]))

                if info.get("top_companies"):
                    elements.append(Paragraph(f"<b>Top Companies:</b> {', '.join(info['top_companies'])}", styles["Normal"]))

                elements.append(Spacer(1, 0.3*inch))
                elements.append(Paragraph("------------------------------------------------------------", styles["Normal"]))
                elements.append(Spacer(1, 0.2*inch))

            doc.build(elements)

            with open(pdf_path, "rb") as f:
                st.download_button("⬇ Click to Download Career Report", f, file_name=pdf_path, mime="application/pdf")

    # ==========================
    # BACK / RESTART BUTTONS
    # ==========================
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 BACK TO PROFILE", key="restart_quiz"):
            st.session_state.page = "home"
            st.rerun()
    with col2:
        if st.button("⬅ Back to Quiz", key="back_to_quiz"):
            st.session_state.page = "quiz"
            st.rerun()
