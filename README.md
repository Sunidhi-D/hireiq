# 🎯 HireIQ – AI-Powered Interview Preparation Platform

HireIQ is an AI-powered mock interview platform that helps candidates prepare for interviews using role-specific questions generated directly from a Job Description. Users can answer through text or voice, receive AI-generated feedback, and improve their interview performance with personalized evaluations.

---

## 🚀 Features

- 📄 Generate interview questions from any Job Description
- 🤖 AI-powered question generation using Llama 3.1
- 🎤 Voice-based interview answers using speech recording
- 📝 Text-based answer submission
- 🔊 Read interview questions aloud
- 📊 AI evaluation with scoring and feedback
- 💡 Ideal answer suggestions for improvement
- 📈 Session summary and overall interview score
- 🎨 Modern dark-themed UI built with Streamlit

---

## 📸 Screenshots

### Landing Page

<img width="953" height="437" alt="Screenshot 2026-06-17 212657" src="https://github.com/user-attachments/assets/8eef0e74-f1cb-468d-b7d9-c699f23937a4" />
<img width="950" height="434" alt="Screenshot 2026-06-17 212722" src="https://github.com/user-attachments/assets/dae11284-1745-4d73-85be-75941b9cc56b" />


### Job Description Input
<img width="692" height="389" alt="Screenshot 2026-06-17 214232" src="https://github.com/user-attachments/assets/af1c49f1-b2f1-4b8a-9aec-ca4e8f82661c" />


### Interview Interface

<img width="706" height="398" alt="Screenshot 2026-06-17 212823" src="https://github.com/user-attachments/assets/7be8ff71-7d22-41ba-9277-a7cef531ded7" />


### Results & Feedback

<img width="933" height="396" alt="Screenshot 2026-06-17 214616" src="https://github.com/user-attachments/assets/62376d16-b75e-4b3a-bc46-1d131a8e937f" />


---

## 🏗️ System Architecture

```text
User
 │
 ▼
Streamlit Frontend
 │
 ├── Job Description Input
 ├── Voice/Text Answer Collection
 └── Results Dashboard
 │
 ▼
LangChain
 │
 ▼
Groq API (Llama 3.1)
 │
 ├── Question Generation
 └── Answer Evaluation
 │
 ▼
Feedback & Scoring
```

---

## ⚙️ Technologies Used

### Frontend
- Streamlit
- HTML
- CSS
- JavaScript

### AI & Backend
- Python
- LangChain
- Groq API
- Llama 3.1 8B Instant

### Speech Processing
- Whisper Large V3
- streamlit-mic-recorder

### Environment Management
- python-dotenv

---

## 📂 Project Structure

```text
HireIQ/
│
├── app.py
├── main2.py
├── .env
├── requirements.txt
├── README.md
│
└── screenshots/
    ├── home.png
    ├── job-description.png
    ├── interview.png
    └── results.png
```

---

## 🔄 Workflow

### Step 1: Enter Job Description

Paste the complete job description including responsibilities, requirements, and technical skills.

### Step 2: Generate Interview Questions

HireIQ analyzes the job description and generates role-specific interview questions using Llama 3.1.

### Step 3: Answer Questions

Choose one of the following modes:

- 🎤 Voice Answer
- ⌨️ Text Answer

### Step 4: AI Evaluation

The AI evaluates each answer and provides:

- Score out of 10
- Strengths
- Areas for Improvement
- Ideal Answer Example

### Step 5: Review Results

View detailed feedback and overall interview performance.

---

## 🧠 AI Capabilities

### Question Generation

The AI generates a balanced mix of:

- Technical Questions
- Behavioral Questions
- Situational Questions
- Role-Specific Questions

### Answer Evaluation

Each answer is assessed based on:

- Relevance
- Technical Accuracy
- Communication Skills
- Completeness
- Problem-Solving Ability

---

## 🛠️ Installation

### Clone the Repository

```bash
git clone https://github.com/yourusername/HireIQ.git
cd HireIQ
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux / Mac

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file in the project root directory.

```env
GROQ_API_KEY=your_groq_api_key
```

### Run the Application

```bash
streamlit run app.py
```

---

## 📊 Example Interview Feedback

### Question

> Can you describe a situation where you had to troubleshoot a complex issue in a version control system and how you resolved it?

### AI Feedback

```text
Score: 8/10

Strengths:
Good explanation of the troubleshooting process and resolution.

Improvements:
Include more technical details and measurable outcomes.

Ideal Answer:
Describe the issue, explain the steps taken to investigate it,
and conclude with the successful resolution and lessons learned.
```

---

## 🎯 Future Enhancements

- Resume Upload and Analysis
- Personalized Interview Recommendations
- Video Interview Simulation
- Interview Performance Analytics
- Downloadable PDF Reports
- Multi-Language Support
- Interview History Tracking

---

## 👩‍💻 Author

**Sunidhi Divekar**

AI & Data Science Engineering Student

HireIQ was developed to help job seekers practice interviews, improve communication skills, and gain confidence before real-world interviews.

---

## 🌟 Key Highlights

- AI-generated role-specific interview questions
- Voice and text answer support
- Real-time speech transcription
- Automated answer evaluation
- Personalized feedback and scoring
- Modern and responsive user interface
- Powered by Groq, LangChain, and Llama 3.1
