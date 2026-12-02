"""Timer for the user study: time how long staff take to find the right fix,
once their usual way and once with TechTriage.
"""
import csv
import time
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent.parent
TASKS = ROOT / "study" / "tasks.csv"
STUDY_LOG = ROOT / "logs" / "study_log.csv"
FIELDS = ["utc_time", "participant", "condition", "task_id", "seconds",
          "answer_given", "source_used", "confidence_1to5"]

st.title("⏱️ Study timer")
st.write("For the facilitator. Pick the participant, condition, and task, read the "
         "scenario aloud, press **Start**, and press **Found it** when they say "
         "they have the fix.")

with open(TASKS, newline="", encoding="utf-8") as f:
    tasks = list(csv.DictReader(f))
task_ids = [t["task_id"] for t in tasks]

c1, c2 = st.columns(2)
participant = c1.text_input("Participant code", placeholder="P1")
condition = c2.selectbox("Condition", ["Usual way", "TechTriage"])
task_id = st.selectbox("Task", task_ids)
task = next(t for t in tasks if t["task_id"] == task_id)
st.info(f"**Scenario {task_id}:** {task['scenario']}")

timer = st.session_state.get("timer")
b1, b2 = st.columns(2)
if b1.button("▶ Start", use_container_width=True, disabled=not participant):
    st.session_state.timer = {"start": time.time(), "task": task_id, "end": None}
    st.rerun()
if b2.button("■ Found it", use_container_width=True, type="primary",
             disabled=not (timer and timer["end"] is None)):
    timer["end"] = time.time()
    st.rerun()

timer = st.session_state.get("timer")
if timer and timer["task"] == task_id:
    if timer["end"] is None:
        st.write("⏳ Timing... (started)")
    else:
        seconds = round(timer["end"] - timer["start"], 1)
        st.success(f"Time: **{seconds} s**")
        with st.form("record"):
            answer_given = st.text_area("What fix did they give? (short)")
            source_used = st.text_input("Where did they find it? (page, Slack, coworker...)")
            conf = st.slider("Their confidence in the answer", 1, 5, 3)
            if st.form_submit_button("Save this task"):
                STUDY_LOG.parent.mkdir(exist_ok=True)
                new = not STUDY_LOG.exists()
                with STUDY_LOG.open("a", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=FIELDS)
                    if new:
                        writer.writeheader()
                    writer.writerow({
                        "utc_time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "participant": participant.strip(), "condition": condition,
                        "task_id": task_id, "seconds": seconds,
                        "answer_given": answer_given.strip(),
                        "source_used": source_used.strip(), "confidence_1to5": conf,
                    })
                st.session_state.pop("timer")
                st.success("Saved. Pick the next task.")

with st.expander("Answer key (facilitator only, for grading afterwards)"):
    st.write(f"**Correct article:** `{task['correct_article']}`")
    st.write(task["key_answer"])

st.divider()
if STUDY_LOG.exists():
    st.caption("Download the log after every session; hosted apps can reset their files.")
    st.download_button("Download study log", STUDY_LOG.read_bytes(),
                       file_name="study_log.csv", mime="text/csv")
