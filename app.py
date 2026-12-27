import html
import os

import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
ANALYZE_URL = f"{API_BASE_URL}/analyze"
FEEDBACK_URL = f"{API_BASE_URL}/feedback"

SAMPLE_REVIEW = (
    "The Acme kettle boils water quickly and looks great on my counter."
)

LABEL_STYLES = {
    "positive": {"emoji": "😊", "color": "#059669", "bg": "#ecfdf5"},
    "negative": {"emoji": "😞", "color": "#dc2626", "bg": "#fef2f2"},
    "neutral": {"emoji": "😐", "color": "#d97706", "bg": "#fffbeb"},
}


def _feedback_not_found_message() -> str:
    return (
        "404 on /feedback — the API on "
        f"{API_BASE_URL} is running **old code** (only /analyze is loaded). "
        "Stop that process and restart: `uvicorn api:app --reload`"
    )


def fetch_saved_feedback() -> list[dict]:
    response = requests.get(FEEDBACK_URL, timeout=30)
    if response.status_code == 404:
        raise RuntimeError(_feedback_not_found_message())
    if not response.ok:
        raise RuntimeError(f"{response.status_code}: could not load saved feedback")
    return response.json()


def save_feedback_to_db(review: str, analysis: dict) -> dict:
    response = requests.post(
        FEEDBACK_URL,
        json={
            "review": review,
            "label": analysis["label"],
            "score": analysis["score"],
            "theme": analysis["theme"],
        },
        timeout=30,
    )
    if response.status_code == 404:
        raise RuntimeError(_feedback_not_found_message())
    if not response.ok:
        detail = response.text
        try:
            detail = response.json().get("detail", detail)
        except ValueError:
            pass
        raise RuntimeError(f"{response.status_code}: {detail}")
    return response.json()


def analyze_review(text: str) -> dict:
    response = requests.post(
        ANALYZE_URL,
        json={"text": text},
        timeout=120,
    )
    if not response.ok:
        detail = response.text
        try:
            detail = response.json().get("detail", detail)
        except ValueError:
            pass
        raise RuntimeError(f"{response.status_code}: {detail}")
    return response.json()


def render_result(data: dict) -> None:
    label = (data.get("label") or "neutral").lower()
    score = int(data.get("score", 0))
    theme = data.get("theme", "—")
    style = LABEL_STYLES.get(label, LABEL_STYLES["neutral"])

    st.markdown(
        f"""
        <div class="result-card">
            <p class="result-kicker">Analysis complete</p>
            <div class="result-grid">
                <div class="metric-block" style="background:{style['bg']}; border-color:{style['color']}33;">
                    <span class="metric-label">Sentiment</span>
                    <span class="metric-value" style="color:{style['color']};">
                        {style['emoji']} {label.capitalize()}
                    </span>
                </div>
                <div class="metric-block">
                    <span class="metric-label">Score</span>
                    <span class="metric-value score-row">
                        {"★" * score}{"☆" * max(0, 5 - score)}
                        <span class="score-num">{score}/5</span>
                    </span>
                </div>
                <div class="metric-block theme-block">
                    <span class="metric-label">Main theme</span>
                    <span class="theme-chip">#{theme}</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_past_review(row: dict) -> None:
    label = (row.get("label") or "neutral").lower()
    score = int(row.get("score", 0))
    theme = row.get("theme", "—")
    review_text = html.escape(row.get("review", ""))
    row_id = row.get("id", "")
    theme_safe = html.escape(str(theme))
    style = LABEL_STYLES.get(label, LABEL_STYLES["neutral"])

    st.markdown(
        f"""
        <div class="past-card">
            <div class="past-header">
                <span class="past-id">#{row_id}</span>
                <span class="past-badge" style="color:{style['color']}; background:{style['bg']};">
                    {style['emoji']} {label.capitalize()}
                </span>
                <span class="past-stars">{"★" * score}{"☆" * max(0, 5 - score)}</span>
                <span class="theme-chip past-theme">#{theme_safe}</span>
            </div>
            <p class="past-review">{review_text}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,600;0,9..40,700;1,9..40,400&display=swap');

        .stApp {
            background: linear-gradient(165deg, #0f172a 0%, #1e293b 45%, #0f172a 100%);
        }
        .block-container {
            max-width: 52rem;
            padding-top: 2rem;
            padding-bottom: 3rem;
            font-family: 'DM Sans', system-ui, sans-serif;
        }
        h1.hero-title {
            font-family: 'DM Sans', system-ui, sans-serif;
            font-weight: 700;
            font-size: 2.35rem;
            letter-spacing: -0.03em;
            margin-bottom: 0.35rem;
            background: linear-gradient(90deg, #f8fafc, #94a3b8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        p.hero-sub {
            color: #94a3b8;
            font-size: 1.05rem;
            margin-bottom: 2rem;
        }
        div[data-testid="stTextArea"] textarea {
            border-radius: 12px;
            border: 1px solid #334155;
            background: #1e293b;
            color: #f1f5f9;
            font-size: 1rem;
            line-height: 1.55;
        }
        div[data-testid="stTextArea"] label {
            color: #cbd5e1 !important;
            font-weight: 600;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
            border: none;
            border-radius: 10px;
            font-weight: 600;
            padding: 0.55rem 1.75rem;
            box-shadow: 0 4px 14px rgba(99, 102, 241, 0.45);
        }
        .stButton > button[kind="primary"]:hover {
            box-shadow: 0 6px 20px rgba(99, 102, 241, 0.55);
        }
        .result-card {
            margin-top: 1.5rem;
            padding: 1.5rem 1.75rem;
            border-radius: 16px;
            background: rgba(30, 41, 59, 0.85);
            border: 1px solid #334155;
            backdrop-filter: blur(8px);
        }
        .result-kicker {
            color: #64748b;
            text-transform: uppercase;
            font-size: 0.72rem;
            letter-spacing: 0.12em;
            font-weight: 600;
            margin: 0 0 1rem 0;
        }
        .result-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
            gap: 1rem;
        }
        .metric-block {
            padding: 1rem 1.1rem;
            border-radius: 12px;
            background: #0f172a;
            border: 1px solid #334155;
        }
        .metric-label {
            display: block;
            color: #94a3b8;
            font-size: 0.78rem;
            font-weight: 600;
            margin-bottom: 0.35rem;
        }
        .metric-value {
            font-size: 1.35rem;
            font-weight: 700;
            color: #f8fafc;
        }
        .score-row {
            color: #fbbf24;
            letter-spacing: 0.05em;
        }
        .score-num {
            color: #e2e8f0;
            font-size: 0.95rem;
            margin-left: 0.5rem;
        }
        .theme-chip {
            display: inline-block;
            padding: 0.35rem 0.85rem;
            border-radius: 999px;
            background: #312e81;
            color: #c7d2fe;
            font-size: 1.1rem;
            font-weight: 600;
        }
        .api-hint {
            color: #64748b;
            font-size: 0.85rem;
            margin-top: 2rem;
        }
        .past-card {
            margin-bottom: 1rem;
            padding: 1.25rem 1.5rem;
            border-radius: 14px;
            background: rgba(15, 23, 42, 0.9);
            border: 1px solid #334155;
        }
        .past-header {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.65rem;
            margin-bottom: 0.75rem;
        }
        .past-id {
            color: #64748b;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .past-badge {
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .past-stars {
            color: #fbbf24;
            font-size: 0.95rem;
            letter-spacing: 0.05em;
        }
        .past-theme {
            font-size: 0.9rem !important;
        }
        .past-review {
            color: #e2e8f0;
            font-size: 0.98rem;
            line-height: 1.55;
            margin: 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Customer Review Analyzer",
        page_icon="💬",
        layout="centered",
        initial_sidebar_state="collapsed",
    )
    inject_styles()

    st.markdown(
        '<h1 class="hero-title">Customer Review Analyzer</h1>'
        '<p class="hero-sub">Paste a review, run analysis through your API, '
        "and get sentiment, score, and theme in seconds.</p>",
        unsafe_allow_html=True,
    )

    if "review_text" not in st.session_state:
        st.session_state.review_text = ""
    if "last_analysis" not in st.session_state:
        st.session_state.last_analysis = None
    if "last_review_for_save" not in st.session_state:
        st.session_state.last_review_for_save = ""
    if "show_past_reviews" not in st.session_state:
        st.session_state.show_past_reviews = False

    tab_analyze, tab_past = st.tabs(["Analyze", "Past reviews"])

    with tab_past:
        st.markdown(
            '<p class="hero-sub" style="margin-bottom:1rem;">'
            "Saved analyses from your SQLite database via the API.</p>",
            unsafe_allow_html=True,
        )
        if st.button("Load past reviews", type="primary", use_container_width=False):
            st.session_state.show_past_reviews = True

        if st.session_state.show_past_reviews:
            with st.spinner("Loading from database…"):
                try:
                    rows = fetch_saved_feedback()
                    if rows:
                        st.caption(f"{len(rows)} saved review(s), newest first.")
                        for row in rows:
                            render_past_review(row)
                    else:
                        st.info("No saved reviews yet. Analyze a review and click **Save review**.")
                except requests.exceptions.ConnectionError:
                    st.error(
                        f"Could not reach the API at **{API_BASE_URL}**. "
                        "Start the server with: `uvicorn api:app --reload`"
                    )
                except RuntimeError as exc:
                    st.error(str(exc))

    with tab_analyze:
        _render_analyze_tab()


def _render_analyze_tab() -> None:
    col_btn, col_sample = st.columns([2, 1])
    with col_sample:
        if st.button("Try sample review", use_container_width=True):
            st.session_state.review_text = SAMPLE_REVIEW

    review = st.text_area(
        "Customer review",
        height=180,
        placeholder="Paste the full customer review here…",
        key="review_text",
        help="Your text is sent to your FastAPI backend only—not directly to Gemini from this UI.",
    )

    with col_btn:
        analyze_clicked = st.button(
            "Analyze review",
            type="primary",
            use_container_width=True,
        )

    if analyze_clicked:
        cleaned = (review or "").strip()
        if not cleaned:
            st.warning("Please paste a review before analyzing.")
        else:
            with st.spinner("Analyzing with your backend…"):
                try:
                    result = analyze_review(cleaned)
                    st.session_state.last_analysis = result
                    st.session_state.last_review_for_save = cleaned
                    render_result(result)
                except requests.exceptions.ConnectionError:
                    st.session_state.last_analysis = None
                    st.error(
                        f"Could not reach the API at **{API_BASE_URL}**. "
                        "Start the server with: `uvicorn api:app --reload`"
                    )
                except requests.exceptions.Timeout:
                    st.session_state.last_analysis = None
                    st.error("The request timed out. The model may be busy—try again shortly.")
                except RuntimeError as exc:
                    st.session_state.last_analysis = None
                    st.error(str(exc))
    elif st.session_state.last_analysis:
        render_result(st.session_state.last_analysis)

    if st.session_state.last_analysis:
        col_save, _ = st.columns([1, 2])
        with col_save:
            if st.button("Save review", use_container_width=True):
                with st.spinner("Saving to database…"):
                    try:
                        saved = save_feedback_to_db(
                            st.session_state.last_review_for_save,
                            st.session_state.last_analysis,
                        )
                        st.success(f"Saved as entry #{saved['id']} in the database.")
                        st.session_state.show_past_reviews = False
                    except requests.exceptions.ConnectionError:
                        st.error(
                            f"Could not reach the API at **{API_BASE_URL}**. "
                            "Start the server with: `uvicorn api:app --reload`"
                        )
                    except RuntimeError as exc:
                        st.error(str(exc))

    st.markdown(
        f'<p class="api-hint">Backend: <code>{API_BASE_URL}</code> '
        f"(override with <code>API_BASE_URL</code> env var)</p>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()