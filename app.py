from dotenv import load_dotenv
import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY")
)

# Chain 1 — Generate interview questions from job description
question_prompt = ChatPromptTemplate.from_template("""
You are an expert technical interviewer. Based on the job description below, generate exactly 5 interview questions.
Mix of: 2 technical questions, 2 situational/behavioural questions, 1 role-specific question.
Format your response as a numbered list (1. 2. 3. 4. 5.) with just the questions, no explanations.

Job Description:
{job_description}

Interview Questions:
""")

question_chain = question_prompt | llm | StrOutputParser()

# Chain 2 — Evaluate candidate's answer
evaluation_prompt = ChatPromptTemplate.from_template("""
You are an expert technical interviewer evaluating a candidate's answer.

Job Description Context:
{job_description}

Interview Question:
{question}

Candidate's Answer:
{answer}

Evaluate the answer and respond in this exact format:
SCORE: X/10
STRENGTHS: (what was good about the answer)
IMPROVEMENTS: (what was missing or could be better)
IDEAL ANSWER: (a brief example of what a strong answer looks like)
""")

evaluation_chain = evaluation_prompt | llm | StrOutputParser()

# Test both chains
print("=== Testing Question Generation ===")
job_desc = "We are looking for a Machine Learning Engineer with experience in Python, TensorFlow, and deploying ML models to production."

questions = question_chain.invoke({"job_description": job_desc})
print(questions)

print("\n=== Testing Evaluation ===")
evaluation = evaluation_chain.invoke({
    "job_description": job_desc,
    "question": "How would you deploy a machine learning model to production?",
    "answer": "I would use Flask to create an API and deploy it on AWS."
})
print(evaluation)