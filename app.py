import streamlit as st

# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="LearnMate AI",
    page_icon="🎓",
    layout="wide"
)

import plotly.express as px
import pandas as pd
import os
import pymupdf
import json




# ==========================================
# LEARNMATE AI - ELEGANT PROFESSIONAL THEME
# ==========================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: #F4F6F8;
    color: #344054;
}

/* Main headings */
h1, h2, h3 {
    color: #263849 !important;
    font-weight: 650 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #263849;
}

[data-testid="stSidebar"] * {
    color: #F8FAFC;
}

/* Buttons */
.stButton > button {
    background: #607D8B;
    color: white;
    border: 1px solid #607D8B;
    border-radius: 8px;
    padding: 10px 22px;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background: #496573;
    color: white;
    border-color: #496573;
}

/* Input fields */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background: #FFFFFF;
    border: 1px solid #D0D5DD;
    border-radius: 8px;
    color: #344054;
}

/* Input focus */
.stTextInput input:focus,
.stTextArea textarea:focus {
    border: 1px solid #78958D;
    box-shadow: 0 0 4px rgba(120,149,141,0.25);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    border-bottom: 1px solid #D0D5DD;
}

.stTabs [data-baseweb="tab"] {
    color: #475467;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    color: #496573 !important;
    border-bottom-color: #78958D !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 18px;
    border: 1px solid #E4E7EC;
    border-left: 4px solid #78958D;
    border-radius: 10px;
    box-shadow: 0 2px 6px rgba(16,24,40,0.04);
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #E4E7EC;
    border-radius: 10px;
}

/* Alerts */
[data-testid="stAlert"] {
    border-radius: 8px;
}

/* Dividers */
hr {
    border-color: #E4E7EC;
}

/* Welcome banner */
.welcome-banner {
    background: linear-gradient(
        110deg,
        #263849,
        #496573
    );
    padding: 20px;
    border-radius: 12px;
    margin: 15px 0 25px 0;
    color: white;
    text-align: center;
}

.welcome-subtitle {
    color: #E8EEF1;
    font-size: 16px;
    margin: 8px 0;
    text-align: center;
}

.welcome-tagline {
    color: #D6E2E2;
    font-size: 14px;
    margin: 8px 0 0;
    text-align: center;
}

.welcome-title {
    color: #FFFFFF !important;
    font-size: 27px;
    font-weight: 700;
    margin: 0;
}

.welcome-subtitle {
    color: #E8EEF1;
    font-size: 16px;
    margin-top: 12px;
}

.welcome-tagline {
    color: #D6E2E2;
    font-size: 14px;
}

/* Professional login card */
[data-testid="stTabs"] {
    max-width: 680px;
    margin: 25px auto !important;
    padding: 25px 30px;
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    box-shadow: 0 5px 20px rgba(38, 56, 73, 0.07);
}

/* Center login heading */
[data-testid="stMainBlockContainer"] h2 {
    text-align: center;
}

/* Login labels */
[data-testid="stTabs"] label {
    color: #344054;
    font-weight: 600;
}

/* Better input spacing */
[data-testid="stTabs"] .stTextInput {
    margin-bottom: 12px;
}

/* Login button */
[data-testid="stTabs"] .stButton > button {
    width: 100%;
    background: #496573;
    border-radius: 8px;
    padding: 11px;
}

/* Login button hover */
[data-testid="stTabs"] .stButton > button:hover {
    background: #344F5D;
}


</style>
""", unsafe_allow_html=True)



from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from dotenv import load_dotenv
from google import genai

from database import (
    save_chat,
    save_quiz,
    save_study_plan,
    get_total_questions,
    get_total_quizzes,
    get_study_plans,
    get_quiz_history,
    get_chat_history,
    register_user,
    verify_user,
    get_user_id,
    get_user_role,
    get_all_students,
    get_total_students,
    get_platform_total_quizzes,
    get_platform_total_study_plans,
    get_student_activity,
    get_student_rankings
)
# =================================
# INDIVIDUAL STUDENT PROGRESS PDF
# =================================

def create_student_progress_pdf(
    username,
    student_id,
    created_at,
    quizzes,
    study_plans,
    chats,
    average_percentage,
    quiz_history
):

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    pdf.setTitle("LearnMate AI Student Progress Report")

    y = height - 55

    def check_page_space(required_space=40):
        nonlocal y

        if y < required_space:
            pdf.showPage()
            y = height - 55

    def draw_section(title):
        nonlocal y

        check_page_space(60)

        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(55, y, title)

        y -= 12
        pdf.line(55, y, width - 55, y)
        y -= 25

    def draw_line(text):
        nonlocal y

        lines = simpleSplit(
            str(text),
            "Helvetica",
            10,
            width - 115
        )

        for line in lines:
            check_page_space(35)

            pdf.setFont("Helvetica", 10)
            pdf.drawString(65, y, line)
            y -= 17

    # TITLE
    pdf.setFont("Helvetica-Bold", 21)
    pdf.drawCentredString(
        width / 2,
        y,
        "LearnMate AI"
    )

    y -= 30

    pdf.setFont("Helvetica-Bold", 15)
    pdf.drawCentredString(
        width / 2,
        y,
        "Student Progress Report"
    )

    y -= 20
    pdf.line(55, y, width - 55, y)
    y -= 35

    # STUDENT INFORMATION
    draw_section("1. Student Information")

    draw_line(f"Student ID: {student_id}")
    draw_line(f"Username: {username}")
    draw_line(f"Registration Date: {created_at}")

    y -= 15

    # LEARNING ACTIVITY
    draw_section("2. Learning Activity")

    draw_line(f"Total Quizzes Attempted: {quizzes}")
    draw_line(f"Study Plans Created: {study_plans}")
    draw_line(f"AI Questions Asked: {chats}")
    draw_line(
        f"Overall Average Quiz Performance: "
        f"{float(average_percentage):.2f}%"
    )

    y -= 15

    # SUBJECT-WISE PERFORMANCE
    draw_section("3. Subject-wise Performance")

    subject_scores = {}

    for record in quiz_history:

        quiz_id, subject, score, total, created_at = record

        if total and total > 0:

            percentage = (score / total) * 100

            subject_name = subject or "Unspecified"

            subject_scores.setdefault(
                subject_name,
                []
            ).append(percentage)

    if subject_scores:

        subject_averages = {}

        for subject, scores in subject_scores.items():

            subject_averages[subject] = (
                sum(scores) / len(scores)
            )

        for subject, average in subject_averages.items():

            draw_line(
                f"{subject}: {average:.2f}% "
                f"({len(subject_scores[subject])} quiz/quiz attempts)"
            )

        # BEST-PERFORMING SUBJECT
        best_subject = max(
            subject_averages,
            key=subject_averages.get
        )

        y -= 15
        draw_section("4. Best-performing Subject")

        draw_line(
            f"{best_subject} - "
            f"{subject_averages[best_subject]:.2f}%"
        )

        # PRACTICE SUGGESTIONS
        y -= 15
        draw_section("5. Suggested Areas for Practice")

        practice_subjects = [
            subject
            for subject, average in subject_averages.items()
            if average < 60
        ]

        if practice_subjects:

            for subject in practice_subjects:
                draw_line(
                    f"{subject}: Consider additional practice "
                    f"and revision."
                )

        else:

            draw_line(
                "No subject currently falls below the "
                "60% practice-suggestion threshold."
            )

    else:

        draw_line(
            "No completed quiz records are available "
            "for subject-wise analysis."
        )

        y -= 15
        draw_section("4. Best-performing Subject")
        draw_line("Not available yet.")

        y -= 15
        draw_section("5. Suggested Areas for Practice")
        draw_line(
            "Complete quizzes to receive subject-wise "
            "practice suggestions."
        )

    # FOOTER
    check_page_space(45)

    y -= 15
    pdf.line(55, y, width - 55, y)

    pdf.setFont("Helvetica-Oblique", 9)
    pdf.drawCentredString(
        width / 2,
        y - 20,
        "Generated by LearnMate AI"
    )

    pdf.save()

    buffer.seek(0)

    return buffer.getvalue()


# ---------------------------------
# STUDENT LOGIN AND REGISTRATION
# ---------------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "role" not in st.session_state:
    st.session_state.role = ""

if "username" not in st.session_state:
    st.session_state.username = ""

if not st.session_state.logged_in:

    st.title("🎓 LearnMate AI")
    
    
    st.markdown("""
    <div class="welcome-banner">
    <h2 class="welcome-title">Welcome to LearnMate AI</h2>
    <p class="welcome-subtitle">Your Smart AI-Powered Learning Companion</p>
    <p class="welcome-tagline">Learn smarter | Practice better | Achieve more</p>
    </div>
    """, unsafe_allow_html=True)

   

  
    st.subheader("Student Login Portal")

    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:

        login_username = st.text_input(
            "Username",
            key="login_username"
        )

        login_password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", key="login_button"):

            if login_username.strip() and login_password:

                if verify_user(login_username.strip(), login_password):

                    st.session_state.logged_in = True
                    st.session_state.username = login_username.strip()
                    st.session_state.user_id = get_user_id(
                        login_username.strip()
                    )
                    st.session_state.role = get_user_role(
                        login_username.strip()
                    )

                    st.success("Login successful!")
                    st.rerun()

                else:

                    st.error("Invalid username or password.")

            else:

                st.warning("Please enter username and password.")

    with tab2:

        new_username = st.text_input(
            "Create Username",
            key="register_username"
        )

        new_password = st.text_input(
            "Create Password",
            type="password",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="confirm_password"
        )

        if st.button("Register", key="register_button"):

            if not new_username.strip() or not new_password:

                st.warning("Please fill in all fields.")

            elif len(new_password) < 8:

                st.warning(
                    "Password must contain at least 8 characters."
                )

            elif new_password != confirm_password:

                st.error("Passwords do not match.")

            else:

                success, message = register_user(
                    new_username.strip(),
                    new_password
                )

                if success:

                    st.success(
                        "Registration successful! Please log in."
                    )

                else:

                    st.error(message)

    st.stop()


# ---------------------------------
# GEMINI API CONFIGURATION
# ---------------------------------

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if API_KEY:
    client = genai.Client(api_key=API_KEY)
else:
    client = None


def ask_gemini(prompt):

    if client is None:
        return "Error: GEMINI_API_KEY is missing. Check your .env file."

    try:

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text

    except Exception as e:

        return f"Error generating response: {e}"


# ---------------------------------
# SESSION STATE
# ---------------------------------

if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = ""

if "quiz_count" not in st.session_state:
    st.session_state.quiz_count = 0

if "quiz_scores" not in st.session_state:
    st.session_state.quiz_scores = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None

if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False

if "quiz_run_id" not in st.session_state:
    st.session_state.quiz_run_id = 0


# ---------------------------------
# APPLICATION TITLE
# ---------------------------------

st.title("🎓 LearnMate AI")

st.caption(
    "Your Personal AI-Powered Learning Assistant"
)

st.sidebar.title("📚 LearnMate AI")

st.sidebar.write(
    f"Logged in as: {st.session_state.username}"
)


# ---------------------------------
# LOGOUT
# ---------------------------------

if st.sidebar.button("Logout"):

    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.user_id = None
    st.session_state.role = ""

    st.rerun()


# ---------------------------------
# PAGE NAVIGATION
# ---------------------------------

pages = [
    "Dashboard",
    "AI Doubt Solver",
    "PDF Learning",
    "Quiz Generator",
    "Study Planner",
    "Performance Analytics"
]

if st.session_state.role == "admin":
    pages.append("Admin Dashboard")

page = st.sidebar.radio(
    "Choose a Module",
    pages
)


# =================================
# 1. DASHBOARD
# =================================

if page == "Dashboard":

    st.header("🏠 Student Dashboard")

    st.write(
        "Welcome to LearnMate AI! "
        "Your smart companion for personalized learning."
    )

    total_questions = get_total_questions(st.session_state.user_id)
    total_quizzes = get_total_quizzes(st.session_state.user_id)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Subjects", "5")

    with col2:
        st.metric("Questions Asked", total_questions)

    with col3:
        st.metric("Quizzes Generated", total_quizzes)

    st.divider()

    st.subheader("✨ Available Learning Modules")

    col1, col2 = st.columns(2)

    with col1:

        st.info(
            "🤖 AI Doubt Solver\n\n"
            "Get explanations for your academic questions."
        )

        st.info(
            "📄 PDF Learning\n\n"
            "Upload study materials and ask questions."
        )

        st.info(
            "📝 Quiz Generator\n\n"
            "Generate and attempt AI-powered quizzes."
        )

    with col2:

        st.info(
            "📅 Study Planner\n\n"
            "Create personalized study schedules."
        )

        st.info(
            "📊 Performance Analytics\n\n"
            "View your learning activity."
        )

    st.success(
        "Select a module from the sidebar to get started!"
    )


# =================================
# 2. AI DOUBT SOLVER
# =================================

elif page == "AI Doubt Solver":

    st.header("🤖 AI Doubt Solver")

    st.write(
        "Ask academic questions and receive "
        "AI-generated explanations."
    )

    question = st.text_area(
        "Enter your question:",
        key="doubt_question",
        placeholder="Example: Explain Object-Oriented Programming."
    )

    if st.button("Get Answer", key="doubt_solver_button"):

        if question.strip():

            with st.spinner("Generating your answer..."):

                prompt = f"""
                You are LearnMate AI, an educational assistant.

                Explain the following question in simple,
                student-friendly language.

                Include:
                1. Definition
                2. Explanation
                3. Important points
                4. Example if needed

                Question: {question}
                """

                answer = ask_gemini(prompt)

                if not answer.startswith("Error"):

                    save_chat(
                        question,
                        answer,
                        st.session_state.user_id
                    )

                    st.session_state.chat_history.append(
                        {
                            "question": question,
                            "answer": answer
                        }
                    )

                    st.subheader("💡 Answer")
                    st.write(answer)

                else:

                    st.error(answer)

        else:

            st.warning("Please enter a question first.")

    st.divider()

    st.subheader("🕘 Previous Conversations")

    saved_chats = get_chat_history(
        st.session_state.user_id
    )

    if saved_chats:

        for record in saved_chats:

            chat_id, old_question, old_answer, created_at = record

            with st.expander(
                f"Question {chat_id}: {old_question}"
            ):

                st.caption(f"Date: {created_at}")

                st.write("**Question:**")
                st.write(old_question)

                st.write("**AI Answer:**")
                st.write(old_answer)

    else:

        st.info(
            "No previous conversations found. "
            "Ask your first question!"
        )


# =================================
# 3. PDF LEARNING
# =================================

elif page == "PDF Learning":

    st.header("📄 PDF Learning")

    st.write(
        "Upload your academic PDF and ask questions "
        "based on its content."
    )

    uploaded_file = st.file_uploader(
        "Upload your PDF file",
        type=["pdf"]
    )

    if uploaded_file is not None:

        try:

            pdf_bytes = uploaded_file.getvalue()

            document = pymupdf.open(
                stream=pdf_bytes,
                filetype="pdf"
            )

            extracted_text = ""

            for page_number, pdf_page in enumerate(document):

                extracted_text += (
                    f"\nPage {page_number + 1}\n"
                    + pdf_page.get_text()
                )

            document.close()

            st.session_state.pdf_text = extracted_text

            st.success(
                "PDF uploaded and text extracted successfully!"
            )

            st.write(
                f"Extracted text length: "
                f"{len(st.session_state.pdf_text)} characters"
            )

        except Exception as e:

            st.error(f"Unable to read PDF: {e}")

    if st.session_state.pdf_text:

        st.divider()

        st.subheader("Ask Questions from Your PDF")

        pdf_question = st.text_input(
            "Enter your question:",
            key="pdf_question"
        )

        if st.button("Ask PDF", key="ask_pdf_button"):

            if pdf_question.strip():

                text = st.session_state.pdf_text

                chunks = [
                    text[i:i + 2000]
                    for i in range(0, len(text), 2000)
                ]

                keywords = pdf_question.lower().split()

                ranked_chunks = sorted(
                    chunks,
                    key=lambda chunk: sum(
                        1 for word in keywords
                        if word in chunk.lower()
                    ),
                    reverse=True
                )

                context = "\n".join(ranked_chunks[:3])

                prompt = f"""
                You are an educational PDF assistant.

                Answer the student's question using
                the provided PDF content.

                If the answer is not available in the PDF,
                clearly mention that.

                PDF CONTENT:
                {context}

                STUDENT QUESTION:
                {pdf_question}
                """

                with st.spinner("Searching your PDF..."):

                    answer = ask_gemini(prompt)

                st.subheader("💡 Answer")
                st.write(answer)

            else:

                st.warning("Please enter a question.")

    else:

        st.info("Upload a PDF to start learning.")


# =================================
# 4. QUIZ GENERATOR
# =================================

elif page == "Quiz Generator":

    st.header("📝 AI Quiz Generator")

    st.write(
        "Generate MCQs, answer them and check your score."
    )

    subject = st.text_input(
        "Enter Subject:",
        key="quiz_subject",
        placeholder="Example: Java, Python, DBMS"
    )

    difficulty = st.selectbox(
        "Select Difficulty:",
        ["Easy", "Medium", "Hard"]
    )

    number = st.number_input(
        "Number of Questions:",
        min_value=1,
        max_value=20,
        value=5
    )

    if st.button("Generate Quiz", key="generate_quiz_button"):

        if subject.strip():

            prompt = f"""
            Generate exactly {int(number)} multiple-choice
            questions about {subject}.

            Difficulty: {difficulty}

            Return ONLY valid JSON. Do not use Markdown.

            Use this exact structure:

            {{
                "questions": [
                    {{
                        "question": "Question text",
                        "options": {{
                            "A": "Option one",
                            "B": "Option two",
                            "C": "Option three",
                            "D": "Option four"
                        }},
                        "correct_answer": "A",
                        "explanation": "Short explanation"
                    }}
                ]
            }}

            Make sure every question has four options.
            The correct_answer must be A, B, C or D.
            """

            with st.spinner("Generating your quiz..."):

                result = ask_gemini(prompt)

                if result.startswith("Error"):

                    st.error(result)

                else:

                    try:

                        clean_result = result.strip()

                        if clean_result.startswith("```"):

                            clean_result = clean_result.split(
                                "\n", 1
                            )[1]

                            clean_result = clean_result.rsplit(
                                "```", 1
                            )[0]

                        quiz = json.loads(clean_result)

                        questions = quiz["questions"]

                        if not questions:
                            raise ValueError(
                                "No questions generated."
                            )

                        for q in questions:

                            if (
                                not isinstance(q.get("options"), dict)
                                or not all(
                                    key in q["options"]
                                    for key in ["A", "B", "C", "D"]
                                )
                                or q.get("correct_answer") not in
                                ["A", "B", "C", "D"]
                            ):

                                raise ValueError(
                                    "Invalid question format."
                                )

                        if len(questions) != int(number):

                            raise ValueError(
                                "Incorrect number of questions. "
                                "Please generate again."
                            )

                        st.session_state.quiz_data = {
                            "subject": subject,
                            "questions": questions
                        }

                        st.session_state.quiz_submitted = False

                        st.session_state.quiz_run_id += 1

                        st.success(
                            "Quiz generated successfully!"
                        )

                    except Exception as e:

                        st.error(
                            f"Unable to process quiz: {e}"
                        )

        else:

            st.warning("Please enter a subject.")

    # DISPLAY QUIZ

    if st.session_state.quiz_data:

        quiz = st.session_state.quiz_data

        questions = quiz["questions"]

        st.divider()

        st.subheader("🎯 Your Quiz")

        st.write("**Subject:**", quiz["subject"])

        if not st.session_state.quiz_submitted:

            answers = []

            for i, q in enumerate(questions):

                st.markdown(
                    f"### Question {i + 1}: {q['question']}"
                )

                selected = st.radio(
                    "Select your answer:",
                    ["A", "B", "C", "D"],
                    format_func=lambda option, opts=q["options"]: (
                        f"{option}. {opts[option]}"
                    ),
                    key=f"quiz_{st.session_state.quiz_run_id}_{i}"
                )

                answers.append(selected)

                st.divider()

            if st.button(
                "Submit Quiz",
                key="submit_quiz_button"
            ):

                score = 0

                for i, q in enumerate(questions):

                    if answers[i] == q["correct_answer"]:
                        score += 1

                total = len(questions)

                save_quiz(
                    quiz["subject"],
                    score,
                    total,
                    st.session_state.user_id
                )

                st.session_state.quiz_submitted = True

                st.session_state.quiz_final_score = score

                st.rerun()

        else:

            score = st.session_state.quiz_final_score

            total = len(questions)

            st.success("Quiz submitted successfully!")

            st.metric(
                "Your Final Score",
                f"{score}/{total}"
            )

            percentage = (score / total) * 100

            st.write(
                f"**Percentage:** {percentage:.1f}%"
            )

            if percentage >= 80:

                st.success("Excellent work! 🌟")

            elif percentage >= 50:

                st.info("Good effort! Keep practising.")

            else:

                st.warning(
                    "Keep learning and try again!"
                )

            st.subheader("📖 Answer Review")

            for i, q in enumerate(questions):

                st.markdown(
                    f"**Question {i + 1}:** {q['question']}"
                )

                selected = st.session_state[
                    f"quiz_{st.session_state.quiz_run_id}_{i}"
                ]

                st.write(
                    "**Your Answer:**",
                    selected,
                    "-",
                    q["options"][selected]
                )

                st.write(
                    "**Correct Answer:**",
                    q["correct_answer"],
                    "-",
                    q["options"][q["correct_answer"]]
                )

                st.write(
                    "**Explanation:**",
                    q.get(
                        "explanation",
                        "No explanation available."
                    )
                )

                st.divider()

            if st.button(
                "Generate Another Quiz",
                key="another_quiz_button"
            ):

                st.session_state.quiz_data = None

                st.session_state.quiz_submitted = False

                st.rerun()

    # PREVIOUS QUIZ HISTORY

    st.divider()

    st.subheader("📚 Previous Quiz History")

    quiz_history = get_quiz_history(
        st.session_state.user_id
    )

    if quiz_history:

        for record in quiz_history:

            quiz_id, subject, score, total_questions, created_at = record

            with st.expander(
                f"Quiz {quiz_id} - {subject}"
            ):

                st.write("**Quiz ID:**", quiz_id)
                st.write("**Subject:**", subject)

                st.write(
                    "**Score:**",
                    f"{score}/{total_questions}"
                )

                st.write(
                    "**Total Questions:**",
                    total_questions
                )

                st.write(
                    "**Generated At:**",
                    created_at
                )

    else:

        st.info(
            "No previous quizzes found. "
            "Generate your first quiz!"
        )


# =================================
# 5. STUDY PLANNER
# =================================

elif page == "Study Planner":

    st.header("📅 AI Study Planner")

    st.write(
        "Create a personalized study timetable "
        "and download it as a PDF."
    )

    def create_study_plan_pdf(
        subject,
        hours,
        goal,
        plan,
        created_at=""
    ):

        buffer = BytesIO()

        pdf = canvas.Canvas(
            buffer,
            pagesize=A4
        )

        width, height = A4

        y = height - 50

        pdf.setTitle("LearnMate AI Study Plan")

        pdf.setFont("Helvetica-Bold", 20)

        pdf.drawString(
            50,
            y,
            "LearnMate AI - Study Plan"
        )

        y -= 40

        pdf.setFont("Helvetica-Bold", 12)

        pdf.drawString(
            50,
            y,
            "Subjects: " + str(subject)
        )

        y -= 25

        pdf.drawString(
            50,
            y,
            "Study Hours Per Day: " + str(hours)
        )

        y -= 25

        if created_at:

            pdf.drawString(
                50,
                y,
                "Created At: " + str(created_at)
            )

            y -= 30

        pdf.setFont("Helvetica-Bold", 12)

        pdf.drawString(
            50,
            y,
            "Learning Goal:"
        )

        y -= 20

        pdf.setFont("Helvetica", 10)

        safe_goal = str(goal).encode(
            "latin-1", "replace"
        ).decode("latin-1")

        goal_lines = simpleSplit(
            safe_goal,
            "Helvetica",
            10,
            width - 100
        )

        for line in goal_lines:

            if y < 50:

                pdf.showPage()
                y = height - 50
                pdf.setFont("Helvetica", 10)

            pdf.drawString(50, y, line)

            y -= 15

        y -= 15

        pdf.setFont("Helvetica-Bold", 14)

        pdf.drawString(
            50,
            y,
            "Your Personalized Study Timetable"
        )

        y -= 30

        pdf.setFont("Helvetica", 10)

        safe_plan = str(plan).encode(
            "latin-1", "replace"
        ).decode("latin-1")

        for paragraph in safe_plan.splitlines():

            lines = simpleSplit(
                paragraph,
                "Helvetica",
                10,
                width - 100
            )

            if not lines:
                y -= 10
                continue

            for line in lines:

                if y < 50:

                    pdf.showPage()
                    y = height - 50
                    pdf.setFont("Helvetica", 10)

                pdf.drawString(50, y, line)

                y -= 15

        pdf.save()

        buffer.seek(0)

        return buffer.getvalue()

    subjects = st.text_input(
        "Enter Subjects:",
        key="planner_subjects",
        placeholder="Example: Java, Python, DBMS"
    )

    hours = st.number_input(
        "Available Study Hours Per Day:",
        min_value=1,
        max_value=12,
        value=3
    )

    goal = st.text_area(
        "Enter Your Learning Goal:",
        key="planner_goal",
        placeholder="Example: Prepare for semester examinations."
    )

    if st.button(
        "Create Study Plan",
        key="create_plan_button"
    ):

        if subjects.strip() and goal.strip():

            prompt = f"""
            Create a personalized study timetable.

            Subjects: {subjects}

            Available Study Hours Per Day: {hours}

            Student Goal: {goal}

            Provide:
            1. Daily study schedule
            2. Time allocation for each subject
            3. Break times
            4. Revision schedule
            5. Study tips

            Make the timetable clear and practical.
            """

            with st.spinner("Creating your study plan..."):

                plan = ask_gemini(prompt)

                if not plan.startswith("Error"):

                    save_study_plan(
                        subjects,
                        hours,
                        goal,
                        plan,
                        st.session_state.user_id
                    )

                    st.subheader("📖 Your Study Plan")

                    st.write(plan)

                    pdf_data = create_study_plan_pdf(
                        subjects,
                        hours,
                        goal,
                        plan
                    )

                    st.download_button(
                        label="📥 Download Study Plan as PDF",
                        data=pdf_data,
                        file_name="LearnMate_Study_Plan.pdf",
                        mime="application/pdf",
                        key="download_new_plan"
                    )

                else:

                    st.error(plan)

        else:

            st.warning(
                "Please enter your subjects and learning goal."
            )

    # PREVIOUS STUDY PLANS

    st.divider()

    st.subheader("📚 Previous Study Plans")

    plans = get_study_plans(
        st.session_state.user_id
    )

    if plans:

        for record in plans:

            plan_id, subject, study_hours, goal, plan, created_at = record

            with st.expander(
                f"Plan {plan_id} - {subject}"
            ):

                st.write("**Subjects:**", subject)
                st.write("**Study Hours:**", study_hours)
                st.write("**Goal:**", goal)
                st.write("**Created At:**", created_at)

                st.write("### Study Plan")

                st.write(plan)

                pdf_data = create_study_plan_pdf(
                    subject,
                    study_hours,
                    goal,
                    plan,
                    created_at
                )

                st.download_button(
                    label="📥 Download This Study Plan",
                    data=pdf_data,
                    file_name=f"LearnMate_Plan_{plan_id}.pdf",
                    mime="application/pdf",
                    key=f"download_plan_{plan_id}"
                )

    else:

        st.info("No previous study plans found.")


# =================================
# 6. PERFORMANCE ANALYTICS
# =================================

elif page == "Performance Analytics":

    st.header("📊 Performance Analytics")

    st.write(
        "Track your learning progress through "
        "interactive charts and saved database records."
    )

    total_questions = get_total_questions(
        st.session_state.user_id
    )

    total_quizzes = get_total_quizzes(
        st.session_state.user_id
    )

    quiz_history = get_quiz_history(
        st.session_state.user_id
    )

    plans = get_study_plans(
        st.session_state.user_id
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Questions Asked", total_questions)

    with col2:
        st.metric("Quizzes Completed", total_quizzes)

    with col3:
        st.metric("Study Plans Created", len(plans))

    st.divider()

    st.subheader("📈 Quiz Performance Over Time")

    if quiz_history:

        chart_data = []

        for record in reversed(quiz_history):

            quiz_id, subject, score, total, created_at = record

            percentage = (
                (score / total) * 100
                if total > 0 else 0
            )

            chart_data.append({
                "Quiz": f"Quiz {quiz_id}",
                "Subject": subject,
                "Score (%)": round(percentage, 2)
            })

        import pandas as pd

        df = pd.DataFrame(chart_data)

        fig = px.line(
            df,
            x="Quiz",
            y="Score (%)",
            color="Subject",
            markers=True,
            title="Quiz Score Progress"
        )

        fig.update_layout(
            yaxis_range=[0, 100]
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("📚 Subject-wise Performance")

        subject_data = (
            df.groupby("Subject")["Score (%)"]
            .mean()
            .reset_index()
        )

        fig2 = px.bar(
            subject_data,
            x="Subject",
            y="Score (%)",
            color="Subject",
            title="Average Score by Subject"
        )

        fig2.update_layout(
            yaxis_range=[0, 100]
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        st.subheader("📝 Quiz Activity")

        for record in quiz_history:

            quiz_id, subject, score, total, created_at = record

            percentage = (
                (score / total) * 100
                if total > 0 else 0
            )

            st.write(
                f"**{subject}** — "
                f"Score: {score}/{total} "
                f"({percentage:.1f}%) "
                f"— {created_at}"
            )

    else:

        st.info(
            "Complete a quiz to see your performance charts."
        )

    st.divider()

    st.subheader("📅 Study Plan Activity")

    if plans:

        for record in plans:

            plan_id, subject, study_hours, goal, plan, created_at = record

            st.write(
                f"**{subject}** — "
                f"{study_hours} hours per day "
                f"({created_at})"
            )

    else:

        st.info(
            "Create study plans to see your activity here."
        )

    st.divider()

    st.success(
        "Your learning activity is stored in the SQLite database."
    )




# =================================
# 7. ADMIN DASHBOARD
# =================================

elif page == "Admin Dashboard":

    st.title("🔐 Admin Dashboard")

    st.write(
        "Welcome to the LearnMate AI administration panel."
    )

    st.divider()

    # PLATFORM STATISTICS

    st.subheader("📊 Platform Statistics")

    total_students = get_total_students()
    total_quizzes = get_platform_total_quizzes()
    total_plans = get_platform_total_study_plans()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Students", total_students)

    with col2:
        st.metric("Total Quizzes", total_quizzes)

    with col3:
        st.metric("Total Study Plans", total_plans)

    st.divider()

    # STUDENT SEARCH

    st.subheader("🔍 Search Students")

    search_username = st.text_input(
        "Search by student username",
        placeholder="Enter username..."
    )

    # GET STUDENT ACTIVITY

    student_activity = get_student_activity()

    if search_username.strip():

        student_activity = [
            student for student in student_activity
            if search_username.lower() in student[1].lower()
        ]

    # STUDENT ACTIVITY TABLE

    st.subheader("👥 Student Activity Monitoring")

    if student_activity:

        activity_data = []

        for student in student_activity:

            (
                student_id,
                username,
                created_at,
                quizzes,
                study_plans,
                chats
            ) = student

            activity_data.append({
                "Student ID": student_id,
                "Username": username,
                "Registration Date": str(created_at),
                "Quizzes Attempted": quizzes,
                "Study Plans Created": study_plans,
                "AI Questions Asked": chats
            })

        df = pd.DataFrame(activity_data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.success(
            f"Showing {len(student_activity)} student(s)."
        )

        # EXPORT STUDENT REPORT

        st.subheader("📥 Download Student Report")

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Student Report (CSV)",
            data=csv_data,
            file_name="LearnMate_AI_Student_Report.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.divider()

        # INDIVIDUAL STUDENT DETAILS

        st.subheader("📋 Individual Student Details")

        student_names = [
            student[1] for student in student_activity
        ]

        selected_student = st.selectbox(
            "Select a student",
            student_names
        )

        selected_record = next(
            student for student in student_activity
            if student[1] == selected_student
        )

        (
            student_id,
            username,
            created_at,
            quizzes,
            study_plans,
            chats
        ) = selected_record

        st.write(f"**Username:** {username}")
        st.write(f"**Student ID:** {student_id}")
        st.write(f"**Registration Date:** {created_at}")

        col1, col2 = st.columns(2)


        with col1:
            st.metric("Quizzes Attempted", quizzes)

        with col2:
            st.metric("Study Plans Created", study_plans)
        col3 = st.columns(1)[0]

        with col3:
            st.metric("AI Questions Asked", chats)
        
            st.divider()

        # STUDENT PROGRESS PDF REPORT

        st.subheader("📄 Download Individual Student Report")

        rankings = get_student_rankings()

        average_percentage = 0

        for record in rankings:
            if record[0] == username:
                average_percentage = record[2]
                break

        # Get the selected student's quiz history
        student_quiz_history = get_quiz_history(student_id)

        pdf_data = create_student_progress_pdf(
            username,
            student_id,
            created_at,
            quizzes,
            study_plans,
            chats,
            average_percentage,
            student_quiz_history
        )  

        st.download_button(
            label="📥 Download Student Progress Report (PDF)",
            data=pdf_data,
            file_name=f"{username}_Progress_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

  
    # =================================
    # STUDENT PERFORMANCE LEADERBOARD
    # =================================

    st.subheader("🏆 Student Performance Leaderboard")

    rankings = get_student_rankings()

    if rankings:

        ranking_data = []

        for rank, student in enumerate(rankings, start=1):

            username, total_quizzes, average_percentage = student

            ranking_data.append({
                "Rank": rank,
                "Student": username,
                "Quizzes Attempted": total_quizzes,
                "Average Score (%)": round(average_percentage, 2)
            })

        ranking_df = pd.DataFrame(ranking_data)

        st.dataframe(
            ranking_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No student performance records available yet.")

    # ---------------------------------
    # STUDENT PERFORMANCE ANALYTICS
    # ---------------------------------

    st.divider()

    st.subheader("📈 Student Performance Analytics")

    if student_activity:

        analytics_data = []

        for student in student_activity:

            student_id, username, created_at, quizzes, study_plans, chats = student

            analytics_data.append({
                "Username": username,
                "Quizzes Attempted": quizzes,
                "Study Plans Created": study_plans,
                "AI Questions Asked": chats
            })

        analytics_df = pd.DataFrame(analytics_data)

        st.markdown("### 📝 Quizzes Attempted by Students")

        quiz_chart = px.bar(
            analytics_df,
            x="Username",
            y="Quizzes Attempted",
            title="Student Quiz Activity",
            text_auto=True
        )

        st.plotly_chart(
            quiz_chart,
            use_container_width=True
        )

        st.markdown("### 📚 Study Plans Created by Students")

        study_chart = px.bar(
            analytics_df,
            x="Username",
            y="Study Plans Created",
            title="Student Study Plan Activity",
            text_auto=True
        )

        st.plotly_chart(
            study_chart,
            use_container_width=True
        )

        st.markdown("### 🤖 AI Questions Asked by Students")

        chat_chart = px.bar(
            analytics_df,
            x="Username",
            y="AI Questions Asked",
            title="AI Doubt Solver Activity",
            text_auto=True
        )

        st.plotly_chart(
            chat_chart,
            use_container_width=True
        )

        st.markdown("### 📊 Overall Student Activity")

        activity_chart = px.bar(
            analytics_df,
            x="Username",
            y=[
                "Quizzes Attempted",
                "Study Plans Created",
                "AI Questions Asked"
            ],
            barmode="group",
            title="Student Activity Comparison"
        )

        st.plotly_chart(
            activity_chart,
            use_container_width=True
        )

    else:
        st.info("No student activity is available for analytics yet.")



    # =================================
    # RECENT STUDENT REGISTRATIONS
    # =================================

    st.divider()

    st.subheader("🆕 Recent Student Registrations")

    search_username = st.text_input(
        "🔍 Search student by username",
        placeholder="Enter username..."
    )

    all_students = get_all_students()

    if all_students:

        # Sort newest registrations first
        recent_students = sorted(
            all_students,
            key=lambda student: student[2] or "",
            reverse=True
        )

        # Search students
        if search_username.strip():

            recent_students = [
                student for student in recent_students
                if search_username.strip().lower()
                in student[1].lower()
            ]

        if recent_students:

            st.success(
                f"Found {len(recent_students)} student(s)."
            )

            registration_data = []

            for student in recent_students:

                student_id, username, created_at = student

                registration_data.append({
                    "Student ID": student_id,
                    "Username": username,
                    "Registration Date": str(created_at)
                })

            registration_df = pd.DataFrame(registration_data)

            st.dataframe(
                registration_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No matching student found. "
                "Please check the username."
            )

    else:

        st.info("No student registrations available.")

    st.divider()

    st.success(
        "LearnMate AI student activity monitoring loaded successfully."
    )

# =================================
# FOOTER
# =================================

st.sidebar.divider()

st.sidebar.caption(
    "LearnMate AI | AI-Powered Personalized Learning"
)