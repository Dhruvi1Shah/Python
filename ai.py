from openai import OpenAI
import json
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

client = OpenAI()

def analyze_resume(resume_text, user_goal):
    prompt = f"""
You are a senior software engineer and hiring manager.

Evaluate the resume based on the user's goal.

user goal:"{user_goal}"

STRICT RULES:
- Extract only relevant skills for this goal
- REMOVE irrelevant tools [excel for backend , etc]
- Identify real gaps
- Generate a roadmap only for missing fields
- Make output DIFFERENT based on goal

Return only JSON:
{{
"skills":[],
"missing_skills":[],
"roadmap":[],
"interview_questions":[]
}}

Resume:
{resume_text}
"""
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.2,
            messages=[
                {"role": "system", "content": "you're a strict hiring manager."},
                {"role": "user", "content": prompt}
            ]
        )

        content = response.choices[0].message.content.strip()

        start = content.find("{")
        end = content.rfind("}") + 1

        return json.loads(content[start:end])
    
    except Exception as e:
        return {
            "skills": [],
            "missing_skills": [],
            "roadmap": [],
            "interview_questions": [],
            "error": str(e)
        }

def analyze_ats(resume_text, job_description):
    prompt = f"""
You are an ATS (Applicant Tracking System) expert.

Analyze the resume against the job description and provide:

- ATS Score: A percentage (0-100) based on keyword match and relevance
- Matched Keywords: List of keywords from job description found in resume
- Missing Keywords: Important keywords from job description not found in resume
- Suggestions: Improvements to increase ATS score

Return only JSON:
{{
"ats_score": 0,
"matched_keywords": [],
"missing_keywords": [],
"suggestions": []
}}

Resume:
{resume_text}

Job Description:
{job_description}
"""
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.2,
            messages=[
                {"role": "system", "content": "You're an ATS analyzer."},
                {"role": "user", "content": prompt}
            ]
        )

        content = response.choices[0].message.content.strip()
        start = content.find("{")
        end = content.rfind("}") + 1

        return json.loads(content[start:end])
    
    except Exception as e:
        return {
            "ats_score": 0,
            "matched_keywords": [],
            "missing_keywords": [],
            "suggestions": [],
            "error": str(e)
        }