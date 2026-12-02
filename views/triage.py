"""Main TechTriage page: staff type the student's problem and get a cited fix."""
import csv
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from answer import answer_question, check_question, get_api_key
from classifier import train_from_csv
from pipeline import load_config, triage
from retrieval import Retriever, load_articles

load_dotenv()
ROOT = Path(__file__).parent.parent
LOG_DIR = ROOT / "logs"
FEEDBACK_LOG = LOG_DIR / "feedback.csv"
FEEDBACK_FIELDS = ["utc_time", "session", "rating", "category", "confidence", "scope",
                   "method", "mode", "escalated", "top_articles", "latency_ms"]

EXAMPLES = [
    "My Xbox connects to dorm wifi but nothing loads",
    "eduroam keeps rejecting my SUNet password",
    "My iPhone keeps asking me to register again",
    "My Instagram account was hacked, can you recover it?",
]

@st.cache_resource
def get_classifier():
    return train_from_csv()


@st.cache_resource(show_spinner="Loading the search model (first time only)...")
def get_retriever(use_embeddings):
    return Retriever(load_articles(), use_embeddings=use_embeddings)


def log_row(path, fields, row):
    LOG_DIR.mkdir(exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if new:
            writer.writeheader()
        writer.writerow(row)


def set_example(text):
    st.session_state.question = text


if "session_id" not in st.session_state:
    st.session_state.session_id = uuid.uuid4().hex[:8]

# ---------------- sidebar ----------------
with st.sidebar:
    st.header("Settings")
    method = st.selectbox(
        "Search method", ["Embedding", "Hybrid", "BM25"],
        help="Embedding (default) matches meaning with Sentence-BERT. BM25 matches words. "
             "Hybrid combines both.")
    has_key = bool(get_api_key())
    use_llm = st.toggle("Write a fix with AI (GPT)", value=has_key, disabled=not has_key,
                        help="Needs OPENAI_API_KEY. Without it, TechTriage shows the "
                             "top article's own steps.")
    st.divider()
    st.caption("Feedback is saved without the question text.")
    if FEEDBACK_LOG.exists():
        st.download_button("Download feedback log", FEEDBACK_LOG.read_bytes(),
                           file_name="feedback.csv", mime="text/csv")

# ---------------- main page ----------------
st.title("🛠️ TechTriage")
st.write("Type what the student said. TechTriage finds the right Stanford help "
         "page and a short fix with sources, or tells you when to escalate.")
st.info("Don't type names, SUNet IDs, emails, MAC addresses, or serial numbers.", icon="🔒")

st.caption("Try an example:")
cols = st.columns(2)
for i, ex in enumerate(EXAMPLES):
    cols[i % 2].button(ex, key=f"ex{i}", on_click=set_example, args=(ex,),
                       use_container_width=True)

question = st.text_area("Student's problem", key="question", height=90,
                        placeholder="e.g. My PS5 says connected but no internet")

if st.button("Find the fix", type="primary", use_container_width=True):
    if not question.strip():
        st.warning("Type the student's problem first.")
    else:
        try:
            q = check_question(question)
            start = time.time()
            want_embeddings = method != "BM25" and not st.session_state.get("embed_failed")
            try:
                retriever = get_retriever(want_embeddings)
                used_method = method if want_embeddings else "BM25"
            except Exception:
                # embedding model couldn't load (e.g. offline): fall back to BM25,
                # and don't retry the download on every search
                st.session_state.embed_failed = True
                retriever = get_retriever(False)
                used_method = "BM25"
            if used_method != method:
                st.caption("Embedding model unavailable, so this search used BM25.")
            result = triage(q, get_classifier(), retriever, method=used_method,
                            config=load_config())
            answer = answer_question(q, result, use_llm=use_llm)
            st.session_state.last = {
                "result": result, "answer": answer, "method": used_method,
                "latency_ms": int((time.time() - start) * 1000), "rated": False,
            }
        except ValueError as error:
            st.error(str(error))
            st.session_state.pop("last", None)

last = st.session_state.get("last")
if last:
    result, answer = last["result"], last["answer"]
    st.divider()
    conf = result["confidence"]
    category = result["category"] if conf >= 0.5 else f"Unsure (best guess: {result['category']})"
    st.markdown(f"**Category:** {category} &nbsp;·&nbsp; **Classifier confidence:** {conf:.0%} "
                f"&nbsp;·&nbsp; **Searched:** {result['scope'] or 'all categories'}")

    if answer["mode"] == "escalate":
        st.error(f"**Escalate.** {answer['note']}", icon="⚠️")
        st.write("Ask a lead on shift. For urgent problems after hours, students can "
                 "call the UIT Service Desk at 650-725-4357.")
    else:
        label = "Suggested fix (AI-written, cited)" if answer["mode"] == "llm" \
            else "Suggested fix (steps from the top article)"
        st.subheader(label)
        for n, step in enumerate(answer["steps"], 1):
            st.markdown(f"{n}. {step}")
        if answer["note"]:
            st.caption(answer["note"])
        st.caption("Check the source before telling the student.")

    if result["results"]:
        st.subheader("Sources")
        for n, art in enumerate(result["results"], 1):
            badge = "Official Stanford page" if art["source_type"] == "official" \
                else "Staff note: confirm with a lead"
            st.markdown(f"**[{n}] [{art['title']}]({art['url']})**  \n"
                        f"<small>{art['source']} · {badge} · {art['category']}</small>",
                        unsafe_allow_html=True)
            with st.expander("Read summary"):
                st.write(art["text"])
                st.caption(f"Match score: {art['score']:.3f}")

    st.divider()
    if last["rated"]:
        st.success("Thanks, feedback saved.")
    else:
        st.write("**Did this help you answer the student?**")
        b1, b2, b3 = st.columns(3)
        for col, rating, text in [(b1, "yes", "👍 Yes"), (b2, "partly", "🤏 Partly"),
                                  (b3, "no", "👎 No")]:
            if col.button(text, key=f"rate_{rating}", use_container_width=True):
                log_row(FEEDBACK_LOG, FEEDBACK_FIELDS, {
                    "utc_time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "session": st.session_state.session_id,
                    "rating": rating,
                    "category": result["category"],
                    "confidence": round(result["confidence"], 3),
                    "scope": result["scope"] or "all",
                    "method": last["method"],
                    "mode": answer["mode"],
                    "escalated": answer["mode"] == "escalate",
                    "top_articles": "|".join(a["id"] for a in result["results"]),
                    "latency_ms": last["latency_ms"],
                })
                last["rated"] = True
                st.rerun()
