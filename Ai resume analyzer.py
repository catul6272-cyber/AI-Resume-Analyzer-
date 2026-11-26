import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from pypdf import PdfReader

# Load API key
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("🤖 AI Resume Analyzer")
st.write("Upload your resume and get AI-powered career insights.")

if not GROQ_API_KEY:
    st.error("Groq API key missing. Please configure your .env file.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

st.subheader("1. Upload Your Resume")

uploaded_file = st.file_uploader(
    "Upload PDF Resume",
    type=["pdf"]
)

st.subheader("2. Job Description")

job_description = st.text_area(
    "Paste the job description here",
    height=180
)
if st.button("Analyze Resume 🚀"):

    if uploaded_file is None:
        st.warning("Please upload your resume.")
        st.stop()

    if not job_description.strip():
        st.warning("Please enter a job description.")
        st.stop()

    try:
        reader = PdfReader(uploaded_file)

        resume_text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

        if not resume_text.strip():
            st.error("Could not extract text from this PDF.")
            st.stop()

        with st.spinner("AI is analyzing your resume..."):

            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {
                        "role": "system",
                        "content": """
                        You are an expert AI Resume Analyzer.
                        Analyze resumes against job descriptions.
                        Provide:
                        1. Resume summary
                        2. Matching skills
                        3. Missing skills
                        4. Resume strengths
                        5. Areas for improvement
                        6. ATS compatibility feedback
                        7. Actionable recommendations
                        Do not invent qualifications or experience.
                        """
                    },
                    {
                        "role": "user",
                        "content": f"""
                        RESUME:
                        {resume_text[:15000]}

                        JOB DESCRIPTION:
                        {job_description[:8000]}

                        Analyze this resume.
                        """
                    }
                ],
                temperature=0.3,
                max_tokens=2000
            )

            result = response.choices[0].message.content

        st.success("Resume analysis completed!")

        st.subheader("📊 AI Analysis Report")
        st.markdown(result)

    except Exception as e:
        st.error(f"Error: {str(e)}")