import streamlit as st

from services import (
    find_saint,
    get_popular_compositions,
    initialize_catalog,
    list_saints,
    search_compositions,
)

st.set_page_config(
    page_title="Saints of Bharath",
    page_icon="🪔",
    layout="wide",
)


@st.cache_resource
def setup():
    initialize_catalog()
    return True


setup()

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Noto+Serif:wght@600&display=swap');

    :root {
        color-scheme: light;
    }

    html, body, [class*="css"] {
        font-family: "DM Sans", sans-serif;
    }

    .stApp {
        color: #29251f;
        background:
            radial-gradient(circle at 12% 8%, rgba(225, 166, 93, 0.08), transparent 28rem),
            linear-gradient(145deg, #f7f5ef 0%, #fffefa 58%, #f2eee5 100%);
    }

    .stApp [data-testid="stMarkdownContainer"],
    .stApp [data-testid="stMarkdownContainer"] p,
    .stApp [data-testid="stMarkdownContainer"] li,
    .stApp label,
    .stApp [data-testid="stChatMessage"] {
        color: #29251f !important;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        color: #29251f !important;
        background: #fffefa;
        border-right: 1px solid #e6e0d5;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-baseweb="select"] * {
        color: #29251f !important;
    }

    [data-testid="stSidebar"] > div {
        padding-top: 2rem;
    }

    [data-testid="stChatMessage"] {
        background: transparent;
    }

    [data-testid="stChatMessage"] > div {
        max-width: 900px;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
        background: transparent;
    }

    [data-testid="stChatInput"] {
        max-width: 900px;
        margin: 0 auto;
    }

    [data-testid="stChatInput"] textarea {
        border: 1px solid #ded5c4 !important;
        border-radius: 18px !important;
        background: #ffffff !important;
        color: #29251f !important;
        caret-color: #29251f;
        box-shadow: 0 10px 35px rgba(91, 69, 38, 0.10);
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #6b6257 !important;
        opacity: 1;
    }

    [data-testid="stSidebar"] button {
        border: 1px solid #ded5c4 !important;
        background: #ffffff !important;
        color: #492d23 !important;
    }

    [data-testid="stSidebar"] button:hover {
        border-color: #a64b32 !important;
        background: #f7eee7 !important;
    }

    .hero {
        max-width: 900px;
        margin: 0.2rem auto 1.2rem;
        text-align: center;
    }

    .hero-mark {
        width: 58px;
        height: 58px;
        margin: 0 auto 0.7rem;
        display: grid;
        place-items: center;
        border-radius: 18px;
        background: linear-gradient(145deg, #a64b32, #7c3025);
        color: #fff7e8;
        font-size: 28px;
        box-shadow: 0 12px 28px rgba(126, 48, 37, 0.20);
    }

    .hero h1 {
        margin: 0;
        color: #44291f;
        font-family: "Noto Serif", serif;
        font-size: clamp(30px, 4vw, 44px);
        letter-spacing: -0.04em;
    }

    .hero p {
        margin: 0.45rem 0 0;
        color: #62594f;
        font-size: 15px;
    }

    .saint-card {
        border: 1px solid #e6dfd1;
        border-radius: 16px;
        padding: 1rem;
        background: rgba(255, 255, 255, 0.72);
    }

    .saint-name {
        color: #44291f;
        font-family: "Noto Serif", serif;
        font-size: 18px;
        font-weight: 600;
    }

    .saint-meta {
        color: #62594f;
        font-size: 13px;
        margin-top: 0.35rem;
    }

    .result-count {
        color: #62594f;
        font-size: 13px;
        text-align: right;
    }

    div[data-testid="stExpander"] {
        border: 1px solid #dfd7c9 !important;
        border-radius: 14px !important;
        background: #ffffff;
        color: #29251f !important;
        box-shadow: 0 5px 18px rgba(88, 69, 43, 0.04);
        margin-bottom: 0.55rem;
    }

    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] [data-testid="stMarkdownContainer"],
    div[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p {
        color: #29251f !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

saints = list_saints()
if not saints:
    st.warning(
        "No data found. Put saints.json in `data/` (or the project root) "
        "and delete `data/saints.db`, then reload."
    )
    st.stop()

# Sidebar filters
with st.sidebar:
    st.markdown("### Explore")
    names = ["All saints"] + [s["name"] for s in saints]
    choice = st.selectbox("Saint", names, index=0)
    st.caption("Filter the conversation by a saint.")

    st.divider()
    st.markdown("### Discover")
    if st.button("Popular compositions", use_container_width=True):
        st.session_state.pending_query = ""
        st.rerun()
    if st.button("Try Kapi raga", use_container_width=True):
        st.session_state.pending_query = "Kapi raga"
        st.rerun()
    if st.button("Tulsidas compositions", use_container_width=True):
        st.session_state.pending_query = "compositions of Tulsidas"
        st.rerun()

saint_id = None
selected_saint = None
if choice != "All saints":
    selected_saint = find_saint(saints, choice)
    if selected_saint is not None:
        saint_id = selected_saint["id"]
    with st.sidebar:
        st.markdown(
            f"""
            <div class="saint-card">
              <div class="saint-name">{selected_saint["name"]}</div>
              <div class="saint-meta">
                Born: {selected_saint["date_of_birth"] or "Unknown"}<br>
                Century: {selected_saint["century"] or "Unknown"}
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if selected_saint["dob_note"]:
            st.caption(selected_saint["dob_note"])

st.markdown(
    """
    <div class="hero">
      <div class="hero-mark">🪔</div>
      <h1>Saints of Bharath</h1>
      <p>A quiet place to discover devotional compositions</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if not st.session_state.messages:
    with st.chat_message("assistant", avatar="🪷"):
        st.markdown(
            "Namaste. Ask naturally for a saint or composition. Try "
            "**“compositions of Tulsidas”**, **“Krishna Nee Begane”**, or "
            "**“compositions in Kapi raga”**."
        )

for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="🪷" if message["role"] == "assistant" else "👤"):
        if message["role"] == "user":
            st.markdown(message["content"])
        else:
            results = message["results"]
            st.markdown(
                f"<div class='result-count'>{len(results)} composition(s) found</div>",
                unsafe_allow_html=True,
            )
            if not results:
                st.markdown("I couldn’t find a matching composition. Try another title, raga, or saint.")
            for c in results:
                with st.expander(f"{c['title']} — {c['saint_name']}"):
                    st.caption(f"Type: {c['type'] or 'Composition'}  •  Raga: {c['raga'] or 'Unknown'}")
                    st.write(c["excerpt"])

pending_query = st.session_state.pop("pending_query", None)
query = st.chat_input(
    "Try “compositions of Tulsidas” or “compositions in Kapi raga”..."
)

if pending_query is not None:
    display_query = "Show popular compositions" if pending_query == "" else pending_query
    st.session_state.messages.append({"role": "user", "content": display_query})
    results = (
        get_popular_compositions(saint_id=saint_id)
        if pending_query == ""
        else search_compositions(query=pending_query, saint_id=saint_id)
    )
    st.session_state.messages.append({"role": "assistant", "results": results})
    st.rerun()
elif query:
    st.session_state.messages.append({"role": "user", "content": query})
    results = search_compositions(query=query, saint_id=saint_id)
    st.session_state.messages.append({"role": "assistant", "results": results})
    st.rerun()