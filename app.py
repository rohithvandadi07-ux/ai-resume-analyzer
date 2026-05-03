import streamlit as st
import PyPDF2
import docx
import io
from groq import Groq
from config import GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY)

st.set_page_config(page_title="📊 AI Resume Analyzer", layout="wide")
st.title("📊 AI Resume Analyzer & Scorer")
st.markdown("### Upload your resume and get instant AI-powered feedback!")

def extract_pdf(file):
    reader = PyPDF2.PdfReader(file)
    return " ".join(page.extract_text() or "" for page in reader.pages)

def extract_docx(file):
    doc = docx.Document(file)
    return " ".join(para.text for para in doc.paragraphs)

def analyze_resume(resume_text, job_desc=None):
    job_section = f"\nJob Description to match against:\n{job_desc}" if job_desc else ""
    prompt = f"""You are an expert HR professional and resume coach. Analyze this resume thoroughly.

Resume:
{resume_text[:6000]}
{job_section}

Provide a detailed analysis in this exact format:

## 📊 Overall Score: [X/100]

## ✅ Strengths
- List 4-5 key strengths found in the resume

## ⚠️ Weaknesses
- List 4-5 areas that need improvement

## 💡 Suggestions
- List 5 specific actionable improvements

## 🎯 Job Match Score: [X/100]
(Score how well this resume matches the job description, or rate general employability if no JD provided)

## 📝 Missing Sections
- List any important resume sections that are missing

## 🔑 Keywords Analysis
- List important keywords present and missing

## 🏆 Final Verdict
Write 2-3 sentences summarizing the resume quality and main recommendation."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1500
    )
    return response.choices[0].message.content

def get_score(analysis_text):
    try:
        import re
        match = re.search(r'Overall Score.*?(\d+)/100', analysis_text)
        if match:
            return int(match.group(1))
    except:
        pass
    return 70

# Sidebar
st.sidebar.header("⚙️ Settings")
st.sidebar.markdown("**Supported formats:**")
st.sidebar.markdown("- 📄 PDF\n- 📝 DOCX (Word)")
st.sidebar.markdown("---")
st.sidebar.markdown("Built by **Rohith V** | [🔗 LinkedIn](https://www.linkedin.com/in/rohithv0507/)")

# Job Description input
job_desc = st.text_area(
    "🎯 Paste Job Description (optional — for job match scoring)",
    placeholder="Paste the job description here to get a match score...",
    height=150
)

# File upload
uploaded = st.file_uploader("📂 Upload Your Resume", type=["pdf", "docx"])

if uploaded:
    # Extract text
    with st.spinner("📖 Reading resume..."):
        if uploaded.name.endswith(".pdf"):
            resume_text = extract_pdf(uploaded)
        else:
            resume_text = extract_docx(io.BytesIO(uploaded.read()))

    if not resume_text.strip():
        st.error("❌ Could not extract text from resume. Make sure it's not a scanned image.")
    else:
        st.success(f"✅ Resume loaded — {len(resume_text)} characters extracted")

        col1, col2 = st.columns([2, 1])
        with col1:
            with st.expander("👀 Preview extracted text"):
                st.text(resume_text[:1000] + "...")

        if st.button("🔍 Analyze Resume", use_container_width=True):
            with st.spinner("🤖 AI is analyzing your resume..."):
                analysis = analyze_resume(resume_text, job_desc if job_desc.strip() else None)
                score = get_score(analysis)

            st.markdown("---")

            # Score display
            col1, col2, col3 = st.columns(3)
            col1.metric("📊 Overall Score", f"{score}/100")
            col2.metric("📄 Resume Length", f"{len(resume_text.split())} words")
            col3.metric("🎯 Job Match", "Yes" if job_desc.strip() else "General")

            # Score bar
            st.markdown("### 📈 Resume Score")
            st.progress(score / 100)
            if score >= 80:
                st.success(f"🏆 Excellent resume! Score: {score}/100")
            elif score >= 60:
                st.warning(f"👍 Good resume with room for improvement. Score: {score}/100")
            else:
                st.error(f"⚠️ Resume needs significant improvement. Score: {score}/100")

            # Full analysis
            st.markdown("---")
            st.markdown("## 🧠 Detailed AI Analysis")
            st.markdown(analysis)

else:
    st.info("👆 Upload your resume to get started!")
    st.markdown("""
    **What you'll get:**
    - 📊 Resume score out of 100
    - ✅ Strengths and ⚠️ weaknesses
    - 💡 Specific improvement suggestions
    - 🎯 Job match score (if JD provided)
    - 🔑 Keywords analysis
    - 📝 Missing sections detection
    """)
