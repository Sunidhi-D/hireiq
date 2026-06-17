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
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400..600&family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
    :root {
        --ink: #EDE9E0;
        --ink-dim: #9C9588;
        --ground: #15140F;
        --panel: #1C1B15;
        --panel-line: #33312540;
        --signal: #E8A33D;
        --signal-dim: #5C4A26;
        --good: #6FA98B;
        --warn: #E8A33D;
        --bad: #C7654A;
    }

    .stApp { background-color: var(--ground); }
    [data-testid="stAppViewContainer"] * { font-family: 'Inter', sans-serif; }

    [data-testid="stSidebar"] {
        background: var(--ground);
        border-right: 1px solid var(--panel-line);
    }
    [data-testid="stSidebar"] > div { padding-top: 1rem; }

    h1, h2, h3 { font-family: 'Fraunces', serif !important; color: var(--ink) !important; letter-spacing: -0.01em; }

    .hireiq-mark {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.7rem;
        letter-spacing: 0.18em;
        color: var(--signal);
        text-transform: uppercase;
    }

    .qtag {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.75rem;
        color: var(--ink-dim);
        letter-spacing: 0.08em;
        border: 1px solid var(--panel-line);
        border-radius: 999px;
        padding: 3px 12px;
        display: inline-block;
    }

    .question-card {
        background: var(--panel);
        border: 1px solid var(--panel-line);
        border-left: 2px solid var(--signal);
        border-radius: 4px;
        padding: 22px 24px;
        margin: 14px 0 18px;
    }
    .question-card .qkicker {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.7rem;
        color: var(--signal);
        letter-spacing: 0.14em;
        text-transform: uppercase;
        margin-bottom: 10px;
        display: block;
    }
    .question-card p.qtext {
        font-family: 'Fraunces', serif;
        font-size: 1.3rem;
        font-weight: 400;
        color: var(--ink);
        line-height: 1.45;
        margin: 0;
    }

    .stButton > button {
        background: var(--signal);
        color: #15140F;
        border: none;
        border-radius: 4px;
        padding: 10px 24px;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        width: 100%;
        transition: opacity 0.15s ease;
    }
    .stButton > button:hover { opacity: 0.85; }
    .stButton > button:disabled { background: var(--panel-line); color: var(--ink-dim); }

    .stTextArea textarea, .stTextInput input {
        background: var(--panel) !important;
        border: 1px solid var(--panel-line) !important;
        color: var(--ink) !important;
        border-radius: 4px !important;
        font-family: 'Inter', sans-serif !important;
    }

    [data-testid="stRadio"] label, [data-testid="stRadio"] p { color: var(--ink) !important; }

    [data-testid="stSelectbox"] label { color: var(--ink-dim) !important; }

    .feature-card {
        background: var(--panel);
        border: 1px solid var(--panel-line);
        border-radius: 4px;
        padding: 24px 20px;
        height: 100%;
    }
    .feature-card .ficon {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.7rem;
        color: var(--signal);
        letter-spacing: 0.1em;
        margin-bottom: 10px;
        display: block;
    }
    .feature-card h4 { font-size: 1.05rem !important; margin: 0 0 4px !important; }
    .feature-card p { color: var(--ink-dim); font-size: 0.85rem; margin: 0; }

    .stat-block {
        background: var(--panel);
        border: 1px solid var(--panel-line);
        border-radius: 4px;
        padding: 18px;
        text-align: center;
    }
    .stat-block .num { font-family: 'Fraunces', serif; font-size: 2rem; font-weight: 500; }
    .stat-block .lab {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.65rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--ink-dim);
        margin-top: 4px;
    }

    .strength { color: var(--good); }
    .improvement { color: var(--warn); }
    .ideal { color: #7FA9C7; }

    [data-testid="stExpander"] {
        background: var(--panel);
        border: 1px solid var(--panel-line) !important;
        border-radius: 4px !important;
    }

    hr { border-color: var(--panel-line) !important; }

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
You are an expert technical interviewer. Based on the job description below, generate exactly {num_questions} interview questions.
Mix technical questions, situational/behavioural questions, and role-specific questions in a sensible proportion for that count.
Format as a numbered list (1. 2. 3. ...) with just the questions, no explanations.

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
        <div style='padding: 4px 4px 18px;'>
            <span class='hireiq-mark'>◆ Interview Prep</span>
            <h2 style='margin:6px 0 2px; font-size:1.7rem;'>HireIQ</h2>
            <p style='color:#9C9588; font-size:0.85rem; margin:0;'>Practice against the role, not a generic question bank.</p>
        </div>
        <hr>
    """, unsafe_allow_html=True)

    if st.session_state.stage != "input":
        total_q = len(st.session_state.questions)
        progress = st.session_state.current_q / total_q if total_q > 0 else 0
        st.markdown("<span class='hireiq-mark'>Session</span>", unsafe_allow_html=True)
        st.progress(progress)
        st.markdown(
            f"<p style='color:#9C9588; font-size:0.85rem; font-family:IBM Plex Mono, monospace;'>{min(st.session_state.current_q + 1, total_q):02d} / {total_q:02d}</p>",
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
            color = "var(--good)" if avg >= 7 else "var(--warn)" if avg >= 5 else "var(--bad)"
            st.markdown("<span class='hireiq-mark'>Result</span>", unsafe_allow_html=True)
            st.markdown(f"<h2 style='color:{color}; margin-top:4px;'>{avg:.1f} / 10</h2>", unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<span class='hireiq-mark'>How it works</span>", unsafe_allow_html=True)
    st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
    for n, step in enumerate([
        "Paste the job description",
        "Choose how many questions",
        "Answer by voice or typing",
        "Get scored with feedback",
        "Review the ideal answer",
    ], start=1):
        st.markdown(
            f"<p style='color:#9C9588; font-size:0.85rem; margin:6px 0; font-family:Inter;'>"
            f"<span style='font-family:IBM Plex Mono, monospace; color:#E8A33D;'>{n:02d}</span> &nbsp; {step}</p>",
            unsafe_allow_html=True
        )

    if st.session_state.stage != "input":
        st.markdown("<hr>", unsafe_allow_html=True)
        if st.button("↺ Start Over"):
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
        <div style='padding: 36px 0 8px;'>
            <span class='hireiq-mark'>◆ Interview Prep</span>
            <h1 style='font-size:3rem; margin:10px 0 6px;'>Rehearse the room<br>before you're in it.</h1>
            <p style='color:#9C9588; font-size:1.05rem; max-width:560px;'>Drop in a job description. HireIQ builds a question set around that exact role, then scores every answer like a real panel would.</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    for col, (tag, title, desc) in zip([col1, col2, col3], [
        ("01", "Role-aware questions", "Generated from the job description, not a generic bank"),
        ("02", "Voice or text", "Speak your answer like a real interview, or type it"),
        ("03", "Scored feedback", "Out of ten, with what to fix and what a strong answer sounds like")
    ]):
        with col:
            st.markdown(f"""
                <div class='feature-card'>
                    <span class='ficon'>{tag}</span>
                    <h4>{title}</h4>
                    <p>{desc}</p>
                </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    st.markdown("<span class='hireiq-mark'>Job description</span>", unsafe_allow_html=True)
    job_desc = st.text_area(
        "Job description",
        placeholder="Paste the full job description here — title, responsibilities, requirements...",
        height=190,
        label_visibility="collapsed"
    )

    col_a, col_b = st.columns([1, 2])
    with col_a:
        num_questions = st.selectbox(
            "Number of questions",
            options=[3, 5, 7, 10,15,20,25,30,35,40,45,50],
            index=1,
            format_func=lambda n: f"{n}"
        )
    with col_b:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)

    if st.button("Generate Interview →"):
        if job_desc.strip():
            with st.spinner("Reading the role and drafting your questions..."):
                raw = question_chain.invoke({
                    "job_description": job_desc,
                    "num_questions": num_questions
                })
                questions = parse_questions(raw)
                if questions:
                    st.session_state.questions = questions
                    st.session_state.job_desc = job_desc
                    st.session_state.current_q = 0
                    st.session_state.evaluations = []
                    st.session_state.stage = "interview"
                    st.rerun()
        else:
            st.warning("Paste a job description first.")


# ─── STAGE 2: INTERVIEW ───
elif st.session_state.stage == "interview":
    q_idx = st.session_state.current_q
    questions = st.session_state.questions
    total = len(questions)

    if q_idx < total:
        st.markdown(
            f"<span class='qtag'>QUESTION {q_idx + 1:02d} / {total:02d}</span>",
            unsafe_allow_html=True
        )

        clean_q = questions[q_idx].replace('"', '').replace("'", "")

        st.markdown(f"""
            <div class='question-card'>
                <span class='qkicker'>Interviewer asks</span>
                <p class='qtext'>{questions[q_idx]}</p>
            </div>
        """, unsafe_allow_html=True)

        if st.button("🔊 Read aloud"):
            st.markdown(f"""
                <script>
                    var msg = new SpeechSynthesisUtterance("{clean_q}");
                    msg.rate = 0.9;
                    window.speechSynthesis.speak(msg);
                </script>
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
    color = "var(--good)" if avg >= 7 else "var(--warn)" if avg >= 5 else "var(--bad)"
    label = "Strong showing." if avg >= 7 else "Solid start — a few gaps to close." if avg >= 5 else "Worth another pass before the real thing."

    st.markdown(f"""
        <div style='padding:30px 0 10px;'>
            <span class='hireiq-mark'>◆ Session complete</span>
            <h1 style='margin:10px 0 4px; font-size:2.6rem;'>{avg:.1f} <span style='color:#9C9588; font-size:1.4rem;'>/ 10</span></h1>
            <p style='color:{color}; font-size:1.05rem;'>{label}</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    for col, (val, label_text, c) in zip([col1, col2, col3], [
        (len(scores), "Answered", "var(--ink)"),
        (sum(1 for s in scores if s >= 7), "Strong", "var(--good)"),
        (sum(1 for s in scores if s < 5), "Needs work", "var(--bad)")
    ]):
        with col:
            st.markdown(f"""
                <div class='stat-block'>
                    <div class='num' style='color:{c}'>{val}</div>
                    <div class='lab'>{label_text}</div>
                </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    st.markdown("<span class='hireiq-mark'>Detailed feedback</span>", unsafe_allow_html=True)
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    for i, (eval_data, score) in enumerate(zip(st.session_state.evaluations, scores)):
        with st.expander(f"Q{i+1}: {eval_data['question'][:80]}... — Score: {eval_data['score']}", expanded=(i == 0)):
            st.markdown(f"**Your answer:** {eval_data['answer']}")
            st.markdown(f"<p class='strength'>✅ <strong>Strengths:</strong> {eval_data['strengths']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p class='improvement'>⚠️ <strong>Improvements:</strong> {eval_data['improvements']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p class='ideal'>💡 <strong>Ideal Answer:</strong> {eval_data['ideal']}</p>", unsafe_allow_html=True)