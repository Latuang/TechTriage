# TechTriage

**An AI copilot for Stanford Student Technical Support staff.** Staff type what a
student said ("my Xbox connects to wifi but nothing loads") and TechTriage returns:

1. the issue category (Wi-Fi, Hardware setup, or Outside support),
2. the three most relevant Stanford help pages, with links,
3. a short step-by-step fix where every step cites its source, **or**
4. an "escalate to a lead" message when nothing in the knowledge base matches.

CS221 Autumn 2026 final project (Impact track), Khup Tuang.

## How it works

```
question ─▶ classifier ─▶ search scope ─▶ retrieval ─▶ escalate?  ─▶ cited fix
            (Lecture 3)   (route if       (BM25 /       (score        (GPT with
                           confident)      SBERT /       threshold)    citations, or
                                           hybrid)                     article steps)
```

| File | What it does |
|---|---|
| `classifier.py` | Bag-of-words multiclass linear classifier, softmax + cross-entropy, trained with gradient descent (CS221 Lecture 3). |
| `retrieval.py` | BM25 keyword search, Sentence-BERT (`all-MiniLM-L6-v2`) meaning search, and hybrid reciprocal rank fusion. |
| `pipeline.py` | Classify, then search only the predicted category if confidence ≥ threshold, then decide whether to escalate. |
| `answer.py` | Blocks obvious personal info, then either asks GPT for a cited fix (checked so every step cites a real article) or shows the top article's own steps. |
| `app.py` | Entry point; sets up the two pages. |
| `views/triage.py` | The page staff use, with 👍 / 🤏 / 👎 feedback logging (no question text saved). |
| `views/study_timer.py` | Facilitator timer for the user study. |
| `data/articles.json` | 27 knowledge-base articles paraphrased from public Stanford IT pages (each has its source URL). Articles marked `staff_note` need a lead's sign-off. |
| `data/questions.csv` | 135 labeled questions (102 train / 33 test) written in students' words. |
| `evaluate.py` | Offline evaluation on the held-out test questions. |
| `config.json` | Thresholds chosen by `evaluate.py --tune` using only the training split. |
| `study/` | Consent form, protocol, tasks with answer key, survey, interview script, analysis script. |

## Run it on your computer

```bash
cd techtriage
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the URL Streamlit prints (usually http://localhost:8501). The first search with
Hybrid or Embedding downloads the Sentence-BERT model (about 90 MB, one time).

**Optional AI-written fixes:** copy `.env.example` to `.env` and add your
`OPENAI_API_KEY`. Without a key, TechTriage shows the top article's own steps, which
still cite their source.

## Deploy (Streamlit Community Cloud, free)

1. Push this repo to GitHub.
2. Go to https://share.streamlit.io, choose **Create app**, pick the repo, branch
   `main`, and main file path `techtriage/app.py`.
3. Under **Advanced settings → Secrets**, add `OPENAI_API_KEY = "sk-..."` (optional).
4. Deploy and share the URL with staff.

Hosted apps can reset their files when they restart, so **download the feedback and
study logs** from the sidebar / Study Timer page after every session.

## Evaluate

```bash
python evaluate.py --tune          # choose thresholds on TRAIN only, save config.json
python evaluate.py --embeddings    # BM25, Sentence-BERT, and Hybrid on the TEST split
```

Results are written to `results/eval_results.md`. Current results on the 33 held-out
questions (27 articles):

| Method | Recall@1 | Recall@3 |
|---|---|---|
| BM25 | 66.7% | 84.8% |
| Sentence-BERT | 75.8% | **97.0%** |
| Hybrid (reciprocal rank fusion) | **78.8%** | 87.9% |

Classifier accuracy: 81.8% (majority baseline 54.5%). To compare methods without touching
the test set, run `python evaluate.py --embeddings --split train`.

## User study

See `study/study_protocol.md`. Short version: 6–10 staff each do 5 timed scenarios
their usual way and 5 with TechTriage (task sets counterbalanced), then a survey and
a short interview. Analyze with:

```bash
python study/analyze_study.py logs/study_log.csv study/grades.csv
```

## Limits

- The test questions were written by the developer, not taken from real tickets, so
  they may be cleaner than what students actually say.
- The knowledge base summarizes public pages as of December 2026; pages change.
  Articles marked "staff note" are the team's own guidance and should be approved by a lead.
- TechTriage suggests; staff decide. Always check the source before telling a student.

## References

- Robertson and Zaragoza (2009). The probabilistic relevance framework: BM25 and beyond.
- Reimers and Gurevych (2019). Sentence-BERT. https://aclanthology.org/D19-1410/
- Lewis et al. (2020). Retrieval-augmented generation. https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html
- Cormack, Clarke, and Büttcher (2009). Reciprocal rank fusion.

## AI-generated vs. human-written files

Required by the CS221 project policy. AI coding tools are allowed in the Impact track.

| Files | Who wrote them |
|---|---|
| `classifier.py`, `retrieval.py`, `pipeline.py`, `answer.py`, `app.py`, `views/*.py`, `evaluate.py`, `scripts/make_questions.py`, `study/analyze_study.py` | Fully AI-generated (Claude, from an earlier ChatGPT-assisted starter), reviewed, run, and tested by Khup Tuang |
| `data/articles.json` | AI-drafted paraphrases of public Stanford pages (source URL on each), reviewed by Khup Tuang |
| `data/questions.csv` | AI-written evaluation questions, reviewed by Khup Tuang |
| `study/*.md`, `study/tasks.csv` | AI-drafted study materials, adapted by Khup Tuang (consent form adapted from CS194H) |
| Problem choice, user interviews, user study sessions, study data, report results | Human (Khup Tuang) |
