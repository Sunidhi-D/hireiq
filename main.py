import streamlit as st
from dotenv import load_dotenv
import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import tempfile
from groq import Groq
import streamlit.components.v1 as components
from streamlit_mic_recorder import mic_recorder


load_dotenv()
try:
    if "GROQ_API_KEY" in st.secrets:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except:
    pass

st.set_page_config(
    page_title="HireIQ",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp { background-color: #0f1117; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1f2e 0%, #141824 100%);
        border-right: 1px solid #2d3748;
    }
    .question-card {
        background: #1a1f2e;
        border: 1px solid #2d3748;
        border-left: 4px solid #F59E0B;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 12px 0;
    }
    .stButton > button {
        background: linear-gradient(135deg, #F59E0B 0%, #EF4444 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 8px 24px;
        font-weight: 600;
        width: 100%;
    }
    .stTextArea textarea {
        background: #1a1f2e;
        border: 1px solid #4a5568;
        color: #e2e8f0;
        border-radius: 8px;
    }
    .strength { color: #10B981; }
    .improvement { color: #F59E0B; }
    .ideal { color: #60A5FA; }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ─── SESSION STATE ───
if "questions" not in st.session_state:
    st.session_state.questions = []
if "current_q" not in st.session_state:
    st.session_state.current_q = 0
if "evaluations" not in st.session_state:
    st.session_state.evaluations = []
if "job_desc" not in st.session_state:
    st.session_state.job_desc = ""
if "stage" not in st.session_state:
    st.session_state.stage = "input"
if "voice_answer" not in st.session_state:
    st.session_state.voice_answer = ""
if "live_transcript" not in st.session_state:
    st.session_state.live_transcript = ""

# ─── LLM SETUP ───
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY")
)

groq_client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

question_prompt = ChatPromptTemplate.from_template("""
You are an expert technical interviewer. Based on the job description below, generate exactly 5 interview questions.
Mix of: 2 technical questions, 2 situational/behavioural questions, 1 role-specific question.
Format as a numbered list (1. 2. 3. 4. 5.) with just the questions, no explanations.

Job Description:
{job_description}

Interview Questions:
""")

evaluation_prompt = ChatPromptTemplate.from_template("""
You are an expert technical interviewer evaluating a candidate's answer.

Job Description Context:
{job_description}

Interview Question:
{question}

Candidate's Answer:
{answer}

Evaluate and respond in this EXACT format:
SCORE: X/10
STRENGTHS: (what was good)
IMPROVEMENTS: (what was missing)
IDEAL ANSWER: (brief example of a strong answer)
""")

question_chain = question_prompt | llm | StrOutputParser()
evaluation_chain = evaluation_prompt | llm | StrOutputParser()


# ─── HELPER FUNCTIONS ───
def parse_questions(raw):
    lines = raw.strip().split('\n')
    questions = []
    for line in lines:
        line = line.strip()
        if line and line[0].isdigit() and '.' in line:
            q = line.split('.', 1)[1].strip()
            if q:
                questions.append(q)
    return questions


def parse_evaluation(raw):
    result = {"score": "", "strengths": "", "improvements": "", "ideal": ""}
    current = None
    for line in raw.strip().split('\n'):
        if line.startswith("SCORE:"):
            result["score"] = line.replace("SCORE:", "").strip()
        elif line.startswith("STRENGTHS:"):
            current = "strengths"
            result["strengths"] = line.replace("STRENGTHS:", "").strip()
        elif line.startswith("IMPROVEMENTS:"):
            current = "improvements"
            result["improvements"] = line.replace("IMPROVEMENTS:", "").strip()
        elif line.startswith("IDEAL ANSWER:"):
            current = "ideal"
            result["ideal"] = line.replace("IDEAL ANSWER:", "").strip()
        elif current and line.strip():
            result[current] += " " + line.strip()
    return result

def live_transcript_component():

    components.html(
        """
        <div style="
            background:#1a1f2e;
            border:1px solid #4a5568;
            border-radius:12px;
            padding:15px;
            color:white;
        ">

        <h4>🎤 Live Transcript</h4>

        <div id="liveText"
             style="
             min-height:120px;
             padding:10px;
             background:#0f1117;
             border-radius:8px;
             ">
        Waiting for speech...
        </div>

        <script>

        let recognition;

        function startRecognition(){

            const SR =
                window.SpeechRecognition ||
                window.webkitSpeechRecognition;

            if(!SR){
                return;
            }

            recognition = new SR();

            recognition.continuous = true;
            recognition.interimResults = true;

            recognition.onresult = function(event){

                let transcript = "";

                for(
                    let i=0;
                    i<event.results.length;
                    i++
                ){
                    transcript +=
                        event.results[i][0].transcript + " ";
                }

                document.getElementById(
                    "liveText"
                ).innerHTML = transcript;
            };

            recognition.start();
        }

        startRecognition();

        </script>
        """,
        height=220,
    )


def voice_input_component():

    audio = mic_recorder(
        start_prompt="🎤 Start Recording",
        stop_prompt="⏹ Stop Recording",
        just_once=True,
        use_container_width=True,
        key="hireiq_recorder"
    )

    if audio:

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".wav"
        ) as f:

            f.write(audio["bytes"])
            temp_audio = f.name

        try:

            with st.spinner("🎧 Whisper is processing..."):

                with open(temp_audio, "rb") as audio_file:

                    result = groq_client.audio.transcriptions.create(
                        file=audio_file,
                        model="whisper-large-v3"
                    )

                st.session_state.voice_answer = result.text
                try:
                    os.remove(temp_audio)
                except:
                    pass

        except Exception as e:
            st.error(f"Transcription failed: {e}")

    if st.session_state.voice_answer:

        st.success("✅ Transcript Ready")

        st.caption(
            f"{len(st.session_state.voice_answer.split())} words captured"
        )

        st.text_area(
            "Final Transcript",
            value=st.session_state.voice_answer,
            height=180,
            disabled=True
        )

    return st.session_state.voice_answer


# ─── SIDEBAR ───
with st.sidebar:
    st.markdown("""
        <div style='text-align:center; padding: 20px 0 10px;'>
            <span style='font-size:3rem'>🎯</span>
            <h2 style='color:#F59E0B; margin:8px 0 4px;'>HireIQ</h2>
            <p style='color:#718096; font-size:0.85rem;'>AI Interview Coach</p>
        </div>
        <hr style='border-color:#2d3748; margin-bottom:20px'>
    """, unsafe_allow_html=True)

    if st.session_state.stage != "input":
        total_q = len(st.session_state.questions)
        progress = st.session_state.current_q / total_q if total_q > 0 else 0
        st.markdown("#### 📊 Progress")
        st.progress(progress)
        st.markdown(
            f"<p style='color:#a0aec0; font-size:0.85rem'>Question {min(st.session_state.current_q + 1, total_q)} of {total_q}</p>",
            unsafe_allow_html=True
        )

    if st.session_state.stage == "results":
        scores = []
        for e in st.session_state.evaluations:
            try:
                scores.append(int(e["score"].split("/")[0].strip()))
            except:
                pass
        if scores:
            avg = sum(scores) / len(scores)
            color = "#10B981" if avg >= 7 else "#F59E0B" if avg >= 5 else "#EF4444"
            st.markdown("#### 🏆 Your Score")
            st.markdown(f"<h2 style='color:{color}; text-align:center'>{avg:.1f}/10</h2>", unsafe_allow_html=True)

    st.markdown("<hr style='border-color:#2d3748'>", unsafe_allow_html=True)
    st.markdown("#### ⚙️ How it works")
    for icon, step in [
        ("📋", "Paste job description"),
        ("🤖", "AI generates 5 questions"),
        ("🎤", "Answer by voice or typing"),
        ("📊", "Get scored with feedback"),
        ("💡", "Review ideal answers"),
    ]:
        st.markdown(f"<p style='color:#a0aec0; font-size:0.85rem; margin:4px 0'>{icon} {step}</p>", unsafe_allow_html=True)

    if st.session_state.stage != "input":
        st.markdown("<hr style='border-color:#2d3748'>", unsafe_allow_html=True)
        if st.button("🔄 Start Over"):
            st.session_state.questions = []
            st.session_state.evaluations = []
            st.session_state.job_desc = ""
            st.session_state.current_q = 0
            st.session_state.stage = "input"
            for key in list(st.session_state.keys()):
                if (
                    key.startswith("voice_")
                    or key.startswith("answer_")
                    or key.startswith("mode_")
                    or key.startswith("live_")
                ):
                    del st.session_state[key]
            for key in list(st.query_params.keys()):
                del st.query_params[key]
            st.rerun()


# ─── STAGE 1: JOB DESCRIPTION INPUT ───
if st.session_state.stage == "input":
    st.markdown("""
        <div style='text-align:center; padding: 40px 20px 20px;'>
            <div style='font-size:4rem'>🎯</div>
            <h1 style='font-size:2.5rem; font-weight:700; background:linear-gradient(135deg,#F59E0B,#EF4444);
                -webkit-background-clip:text; -webkit-text-fill-color:transparent;'>HireIQ</h1>
            <p style='color:#718096'>Your personal AI interview coach.</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    for col, (icon, title, desc) in zip([col1, col2, col3], [
        ("🤖", "AI Questions", "Role-specific questions from any job description"),
        ("🎤", "Voice Input", "Speak your answers like a real interview"),
        ("📊", "Instant Scoring", "Score out of 10 with detailed feedback")
    ]):
        with col:
            st.markdown(f"""
                <div style='background:#1a1f2e; border:1px solid #2d3748; border-radius:12px;
                    padding:20px; text-align:center; margin-bottom:20px'>
                    <div style='font-size:2rem'>{icon}</div>
                    <h4 style='color:#e2e8f0; margin:8px 0 4px'>{title}</h4>
                    <p style='color:#718096; font-size:0.85rem'>{desc}</p>
                </div>""", unsafe_allow_html=True)

    st.markdown("#### 📋 Paste Job Description")
    job_desc = st.text_area(
        "Job description",
        placeholder="Paste the full job description here...",
        height=200,
        label_visibility="collapsed"
    )

    if st.button("🚀 Generate Interview Questions"):
        if job_desc.strip():
            with st.spinner("Generating your personalized interview questions..."):
                raw = question_chain.invoke({"job_description": job_desc})
                questions = parse_questions(raw)
                if questions:
                    st.session_state.questions = questions
                    st.session_state.job_desc = job_desc
                    st.session_state.current_q = 0
                    st.session_state.evaluations = []
                    st.session_state.stage = "interview"
                    st.rerun()
        else:
            st.warning("Please paste a job description first!")


# ─── STAGE 2: INTERVIEW ───
elif st.session_state.stage == "interview":
    q_idx = st.session_state.current_q
    questions = st.session_state.questions
    total = len(questions)

    if q_idx < total:
        st.markdown(f"<h2 style='color:#e2e8f0'>Question {q_idx + 1} of {total}</h2>", unsafe_allow_html=True)

        clean_q = questions[q_idx].replace('"', '').replace("'", "")

        if st.button("🔊 Read Question Aloud"):
            st.markdown(f"""
                <script>
                    var msg = new SpeechSynthesisUtterance("{clean_q}");
                    msg.rate = 0.9;
                    window.speechSynthesis.speak(msg);
                </script>
            """, unsafe_allow_html=True)

        st.markdown(f"""
            <div class='question-card'>
                <p style='color:#F59E0B; font-size:0.8rem; margin-bottom:8px;
                    text-transform:uppercase; letter-spacing:0.05em'>Interview Question</p>
                <p style='color:#e2e8f0; font-size:1.1rem; margin:0'>{questions[q_idx]}</p>
            </div>
        """, unsafe_allow_html=True)

        input_mode = st.radio(
            "Answer mode:",
            ["⌨️ Type answer", "🎤 Speak answer"],
            horizontal=True,
            key=f"mode_{q_idx}"
        )

        if input_mode == "🎤 Speak answer":

            live_transcript_component()

            voice_answer = voice_input_component()

            if st.button(
                "✅ Submit Answer & Get Feedback",
                key=f"submit_voice_{q_idx}"
            ):
                

                if not voice_answer.strip():

                    st.error(
                        "Please record your answer first."
                    )

                    st.stop()

                with st.spinner(
                    "Evaluating your answer..."
                ):

                    raw_eval = evaluation_chain.invoke({
                        "job_description":
                            st.session_state.job_desc,
                        "question":
                            questions[q_idx],
                        "answer":
                            voice_answer
                    })

                    evaluation = parse_evaluation(
                        raw_eval
                    )

                    evaluation["question"] = questions[q_idx]
                    evaluation["answer"] = voice_answer

                    st.session_state.evaluations.append(
                        evaluation
                    )

                    st.session_state.current_q += 1

                    st.session_state.voice_answer = ""

                    if (
                        st.session_state.current_q
                        >= total
                    ):
                        st.session_state.stage = "results"

                    st.rerun()

        else:
            answer = st.text_area(
                "Your Answer",
                placeholder="Type your answer here...",
                height=180,
                key=f"answer_{q_idx}"
            )
            if st.button("✅ Submit Answer & Get Feedback", key=f"submit_text_{q_idx}"):
                if answer.strip():
                    with st.spinner("Evaluating your answer..."):
                        raw_eval = evaluation_chain.invoke({
                            "job_description": st.session_state.job_desc,
                            "question": questions[q_idx],
                            "answer": answer
                        })
                        evaluation = parse_evaluation(raw_eval)
                        evaluation["question"] = questions[q_idx]
                        evaluation["answer"] = answer
                        st.session_state.evaluations.append(evaluation)
                        st.session_state.current_q += 1
                        if st.session_state.current_q >= total:
                            st.session_state.stage = "results"
                        st.rerun()
                else:
                    st.warning("Please type your answer first!")


# ─── STAGE 3: RESULTS ───
elif st.session_state.stage == "results":
    scores = []
    for e in st.session_state.evaluations:
        try:
            scores.append(int(e["score"].split("/")[0].strip()))
        except:
            scores.append(0)

    avg = sum(scores) / len(scores) if scores else 0
    color = "#10B981" if avg >= 7 else "#F59E0B" if avg >= 5 else "#EF4444"
    label = "Excellent! 🎉" if avg >= 7 else "Good effort! Keep practicing 💪" if avg >= 5 else "Needs more practice 📚"

    st.markdown(f"""
        <div style='text-align:center; padding:30px 0'>
            <h1 style='color:#e2e8f0'>Interview Complete!</h1>
            <h2 style='color:{color}; font-size:3rem'>{avg:.1f}/10</h2>
            <p style='color:{color}; font-size:1.2rem'>{label}</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    for col, (val, label_text, c) in zip([col1, col2, col3], [
        (len(scores), "Questions Answered", "#F59E0B"),
        (sum(1 for s in scores if s >= 7), "Strong Answers", "#10B981"),
        (sum(1 for s in scores if s < 5), "Need Improvement", "#EF4444")
    ]):
        with col:
            st.markdown(f"""
                <div style='background:#1a1f2e; border:1px solid #2d3748; border-radius:12px;
                    padding:16px; text-align:center'>
                    <div style='font-size:1.8rem; color:{c}; font-weight:700'>{val}</div>
                    <div style='color:#718096; font-size:0.75rem; text-transform:uppercase'>{label_text}</div>
                </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("## 📋 Detailed Feedback")

    for i, (eval_data, score) in enumerate(zip(st.session_state.evaluations, scores)):
        with st.expander(f"Q{i+1}: {eval_data['question'][:80]}... — Score: {eval_data['score']}", expanded=(i == 0)):
            st.markdown(f"**Your answer:** {eval_data['answer']}")
            st.markdown(f"<p class='strength'>✅ <strong>Strengths:</strong> {eval_data['strengths']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p class='improvement'>⚠️ <strong>Improvements:</strong> {eval_data['improvements']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p class='ideal'>💡 <strong>Ideal Answer:</strong> {eval_data['ideal']}</p>", unsafe_allow_html=True)