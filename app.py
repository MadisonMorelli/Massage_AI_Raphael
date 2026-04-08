import streamlit as st
import random
from ai import ask_ai_stream
from quiz import load_questions_for_chapter, build_mc_options, clean_answer

st.set_page_config(page_title="Raphael Study Buddy", layout="wide")

# ===================== MEMORY =====================
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

mode = st.sidebar.radio("Mode", ["Chat", "Quiz", "Flashcards"])


# ===================== CHAT =====================
if mode == "Chat":
    st.title("💖 Raphael AI")

    # --- Display chat history ---
    for role, msg in st.session_state.chat_history:
        if role == "user":
            st.markdown(f"""
            <div style="text-align:right;">
                <div style="
                    display:inline-block;
                    background:#DCF8C6;
                    padding:10px;
                    border-radius:10px;
                    margin:5px;
                    max-width:70%;
                ">
                {msg}
                </div>
            </div>
            """, unsafe_allow_html=True)

        else:
            st.markdown(f"""
            <div style="text-align:left;">
                <div style="
                    display:inline-block;
                    background:#F1F0F0;
                    padding:10px;
                    border-radius:10px;
                    margin:5px;
                    max-width:70%;
                ">
                {msg}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # --- Input ---
    user_input = st.text_input("Type your message...")

    if st.button("Send") and user_input:
        # Save user message
        st.session_state.chat_history.append(("user", user_input))

        response_box = st.empty()
        full_response = ""

        with st.spinner("🕊️ Raphael is thinking..."):
            for chunk in ask_ai_stream(user_input):
                full_response += chunk
                response_box.markdown(f"""
                <div style="text-align:left;">
                    <div style="
                        display:inline-block;
                        background:#F1F0F0;
                        padding:10px;
                        border-radius:10px;
                        margin:5px;
                        max-width:70%;
                    ">
                    {full_response}▌
                    </div>
                </div>
                """, unsafe_allow_html=True)

        # Save final response (remove cursor ▌)
        st.session_state.chat_history.append(("ai", full_response))

        st.rerun()


# ===================== QUIZ =====================
elif mode == "Quiz":
    st.title("📘 Quiz Mode")

    chapter = st.selectbox(
        "Chapter",
        ["All chapters"] + [f"Chapter {i}" for i in range(1, 14)]
    )

    if st.button("Start Quiz"):
        items = load_questions_for_chapter(chapter)
        random.shuffle(items)

        st.session_state.quiz_items = items
        st.session_state.quiz_index = 0
        st.session_state.quiz_score = 0
        st.session_state.quiz_answered = False
        st.session_state.quiz_result = ""

    items = st.session_state.get("quiz_items", [])

    if not items:
        st.info("Start quiz")
    else:
        i = st.session_state.quiz_index
        st.write(f"Score: {st.session_state.quiz_score} / {len(items)}")

        if i >= len(items):
            st.success("Quiz finished!")
        else:
            item = items[i]

            if "options" not in item:
                opts, correct = build_mc_options(items, i)
                item["options"] = opts
                item["correct"] = correct

            st.subheader(item["question"])

            selected = st.radio(
                "Choose:",
                item["options"],
                key=f"quiz_{i}"
            )

            if not st.session_state.quiz_answered:
                if st.button("Submit"):
                    if selected.lower() == item["correct"].lower():
                        st.session_state.quiz_score += 1
                        st.session_state.quiz_result = "✅ Correct"
                    else:
                        st.session_state.quiz_result = f"❌ Wrong — {item['correct']}"

                    st.session_state.quiz_answered = True
                    st.rerun()
            else:
                st.write(st.session_state.quiz_result)

                if st.button("Next Question"):
                    st.session_state.quiz_index += 1
                    st.session_state.quiz_answered = False
                    st.session_state.quiz_result = ""
                    st.rerun()


# ===================== FLASHCARDS =====================
elif mode == "Flashcards":
    st.title("🧠 Flashcards")

    chapter = st.selectbox(
        "Chapter",
        ["All chapters"] + [f"Chapter {i}" for i in range(1, 14)]
    )

    if st.button("Start Flashcards"):
        items = load_questions_for_chapter(chapter)
        random.shuffle(items)

        st.session_state.flash_items = items
        st.session_state.flash_index = 0
        st.session_state.flash_show = False

    items = st.session_state.get("flash_items", [])

    if not items:
        st.info("Start flashcards")
    else:
        i = st.session_state.flash_index

        if i >= len(items):
            st.success("Done!")
        else:
            item = items[i]

            answer = clean_answer(item["answer"], item["choices"])
            text = answer if st.session_state.flash_show else item["question"]

            st.markdown(f"""
            <div style="
                height:350px;
                display:flex;
                align-items:center;
                justify-content:center;
                text-align:center;
                font-size:26px;
                background:white;
                border-radius:20px;
                box-shadow:0 0 20px rgba(0,0,0,0.2);
                cursor:pointer;
            ">
            {text}
            </div>
            """, unsafe_allow_html=True)

            if st.button("Flip"):
                st.session_state.flash_show = not st.session_state.flash_show
                st.rerun()

            col1, col2 = st.columns(2)

            with col1:
                if st.button("⬅"):
                    if i > 0:
                        st.session_state.flash_index -= 1
                        st.session_state.flash_show = False
                        st.rerun()

            with col2:
                if st.button("➡"):
                    st.session_state.flash_index += 1
                    st.session_state.flash_show = False
                    st.rerun()