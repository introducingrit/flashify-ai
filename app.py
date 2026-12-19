
import streamlit as st
from dotenv import load_dotenv
from PIL import Image
from pathlib import Path
from html import escape

import os
import random
import json
import csv
import io
import base64

# ==================================================
# PAGE CONFIGURATION
# ==================================================

load_dotenv()

st.set_page_config(
    page_title="Flashify AI",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# API CONFIGURATION
# ==================================================

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error(
        "Groq API key not found. "
        "Please check your .env file."
    )
    st.stop()

from ai_engine import generate_flashcards


# ==================================================
# SESSION STATE
# ==================================================

defaults = {
    "flashcards": [],
    "current_card": 0,
    "show_answer": False,
    "review_status": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# CUSTOM CSS
# ==================================================

css_path = Path(__file__).parent / "style.css"

if css_path.exists():
    st.html(
        f"<style>{css_path.read_text(encoding='utf-8')}</style>"
    )
else:
    st.warning("Custom stylesheet not found.")


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def section_heading(title, description=None):

    caption = ""

    if description:
        caption = (
            f'<div class="section-caption">'
            f'{escape(description)}</div>'
        )

    st.html(f"""
    <h2 class="section-heading">
        {escape(title)}
    </h2>
    {caption}
    """)


def change_card(index):

    st.session_state.current_card = index
    st.session_state.show_answer = False


def review_card(card_id, review):

    st.session_state.review_status[card_id] = review

    total = len(st.session_state.flashcards)

    if st.session_state.current_card < total - 1:
        st.session_state.current_card += 1

    st.session_state.show_answer = False


def restart_revision():

    st.session_state.current_card = 0
    st.session_state.show_answer = False
    st.session_state.review_status = {}


def shuffle_cards():

    random.shuffle(st.session_state.flashcards)

    st.session_state.current_card = 0
    st.session_state.show_answer = False


def toggle_answer():

    st.session_state.show_answer = (
        not st.session_state.show_answer
    )


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.html("""
    <div class="sidebar-brand">

        <div class="sidebar-brand-name">
            ❧ Flashify AI
        </div>

        <div class="sidebar-brand-label">
            INTELLIGENT LEARNING
        </div>

        <div class="sidebar-tagline">
            Learn gently. Remember deeply.
        </div>

    </div>
    """)

    st.divider()

    st.html("""
    <div class="sidebar-heading">
        Study preferences
    </div>
    """)

    

    generation_mode = st.radio(
        "Generation mode",
        ["Automatic", "Custom"],
        index=0,
        help="Let AI decide the card count or choose it yourself."
    )

    if generation_mode == "Automatic":

        count = None

        st.html("""
        <div class="generation-info">
            <div class="generation-info-title">
                ✧ Intelligent generation
            </div>
            <p>
                AI determines the appropriate number of
                flashcards based on the length, complexity
                and key concepts of your study material.
            </p>
            <span>Up to 50 meaningful flashcards</span>
        </div>
        """)

    else:

        count = st.slider(
            "Number of flashcards",
            min_value=3,
            max_value=50,
            value=10,
            step=1
        )

        st.caption(
            f"Your target is {count} flashcards."
        )




    difficulty = st.selectbox(
        "Difficulty level",
        ["Easy", "Medium", "Hard"],
        index=1
    )

    st.caption(
        "Personalize your flashcards to match "
        "your learning style."
    )

    st.divider()

    st.html("""
    <div class="sidebar-heading">
        Getting started
    </div>
    """)

    st.markdown("""
    1. Choose an input method.
    2. Add your study material.
    3. Generate your flashcards.
    4. Reveal and review answers.
    5. Track your learning progress.
    """)

    st.divider()

    st.html("""
    <div class="sidebar-heading">
        Appearance
    </div>
    """)

    st.caption(
        "Switch between light and dark themes "
        "using Settings in the top-right menu."
    )

    st.divider()

    st.html("""
    <div style="
        padding: 12px;
        border-radius: 10px;
        background: #78937812;
        border: 1px solid #78937840;
        font-size: 13px;
    ">
        <span style="color: #789378;">●</span>
        Groq API key configured
    </div>
    """)

    st.caption(
        "Internet connection required for AI processing."
    )

    st.divider()

    st.caption("FLASHIFY AI · V1.0.0")
    st.caption("Designed & Developed by Ritaja")


# ==================================================
# HERO SECTION
# ==================================================

st.html("""
<div class="hero">

    <div class="hero-content">

        <div class="hero-label">
            YOUR PERSONAL STUDY SPACE
        </div>

        <h1>
            Make learning<br>
            feel natural.
        </h1>

        <p>
            Meet Flashify AI, your intelligent study
            companion. Transform handwritten notes,
            pictures and text into meaningful flashcards.
        </p>

    </div>

    <div class="botanical-plant" aria-hidden="true">
        <div class="plant-stem"></div>
        <div class="plant-leaf leaf-1"></div>
        <div class="plant-leaf leaf-2"></div>
        <div class="plant-leaf leaf-3"></div>
        <div class="plant-leaf leaf-4"></div>
        <div class="plant-leaf leaf-5"></div>
        <div class="plant-leaf leaf-6"></div>
        <div class="plant-leaf leaf-7"></div>
    </div>

</div>
""")




# ==================================================
# INPUT SECTION
# ==================================================

section_heading(
    "Add your study material",
    "Choose how you would like to add your notes."
)

mode = st.radio(
    "Choose your input method",
    [
        "Text Notes",
        "Gallery Upload",
        "Camera Capture"
    ],
    horizontal=True,
    label_visibility="collapsed"
)

notes = ""
images = []
input_valid = True


# ==================================================
# TEXT INPUT
# ==================================================

if mode == "Text Notes":

    notes = st.text_area(
        "Your study notes",
        placeholder=(
            "Paste your lecture notes, definitions, "
            "study material or textbook content here..."
        ),
        height=240
    )

    if notes.strip():

        word_count = len(notes.split())

        st.caption(
            f"{word_count} words · Ready to generate"
        )

    else:

        st.caption(
            "Add your notes to begin creating flashcards."
        )


# ==================================================
# GALLERY UPLOAD
# ==================================================

elif mode == "Gallery Upload":

    uploaded_files = st.file_uploader(
        "Upload pictures of your notes",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
        help="Upload up to 3 images at a time."
    )

    if uploaded_files:

        if len(uploaded_files) > 3:

            input_valid = False

            st.warning(
                "Please select a maximum of 3 images."
            )

        else:

            columns = st.columns(len(uploaded_files))

            for i, file in enumerate(uploaded_files):

                try:

                    image = Image.open(file).copy()
                    images.append(image)

                    with columns[i]:

                        st.image(
                            image,
                            caption=file.name,
                            use_container_width=True
                        )

                except Exception:

                    st.warning(
                        f"Unable to read {file.name}"
                    )

            if images:

                st.caption(
                    f"✓ {len(images)} image(s) ready"
                )

    st.caption(
        "For better results, use clear, well-lit "
        "pictures of your notes."
    )


# ==================================================
# CAMERA CAPTURE
# ==================================================

elif mode == "Camera Capture":

    photo = st.camera_input(
        "Capture your handwritten notes"
    )

    if photo:

        try:

            image = Image.open(photo).copy()
            images.append(image)

            st.caption(
                "✓ Picture captured successfully"
            )

        except Exception:

            st.error(
                "Unable to process the captured image."
            )

    st.caption(
        "Position your notes clearly inside the camera frame."
    )


# ==================================================
# GENERATE FLASHCARDS
# ==================================================

st.caption(
    "Your submitted notes and images are sent "
    "to Groq for AI processing."
)

st.divider()


generate_label = (
    "✧ Generate flashcards"
    if generation_mode == "Automatic"
    else f"✧ Generate {count} flashcards"
)

if st.button(
    generate_label,
    type="primary",
    use_container_width=True,
    disabled=not input_valid
):


    if not notes.strip() and not images:

        st.warning(
            "Please add study notes or upload an image."
        )

    elif len(images) > 3:

        st.warning(
            "Please upload a maximum of 3 images."
        )

    else:

        with st.spinner(
            "Analyzing your study material..."
        ):

            try:

                cards = generate_flashcards(
                    notes,
                    images,
                    count,
                    difficulty
                )

                if not cards:

                    raise ValueError(
                        "No flashcards were generated."
                    )

                # Assign unique IDs

                for i, card in enumerate(cards):
                    card["id"] = i

                # Save flashcards

                st.session_state.flashcards = cards
                st.session_state.current_card = 0
                st.session_state.show_answer = False
                st.session_state.review_status = {}

                st.html(f"""
                <div style="
                    padding: 16px 20px;
                    background: #78937815;
                    border: 1px solid #78937850;
                    border-radius: 12px;
                    margin-top: 12px;
                    font-size: 14px;
                ">
                    <span style="color: #789378;">
                        ✓
                    </span>
                    {len(cards)} flashcards are ready.
                    Your learning session awaits.
                </div>
                """)

            except Exception as e:

                error = str(e).lower()

                if (
                    "429" in error
                    or "rate_limit" in error
                ):

                    st.error(
                        "API rate limit reached. "
                        "Please wait and try again."
                    )

                elif (
                    "401" in error
                    or "invalid_api_key" in error
                ):

                    st.error(
                        "Invalid Groq API key. "
                        "Please check your .env file."
                    )

                elif (
                    "model_not_found" in error
                    or "model_decommissioned" in error
                ):

                    st.error(
                        "The configured AI model is unavailable. "
                        "Check GROQ_MODEL in your .env file."
                    )

                elif (
                    "connection" in error
                    or "timeout" in error
                ):

                    st.error(
                        "Unable to connect to Groq. "
                        "Check your internet connection."
                    )

                elif isinstance(e, ValueError):

                    st.error(
                        "The AI could not produce valid flashcards. "
                        "Please try clearer study material."
                    )

                else:

                    st.error(
                        "Unable to generate flashcards. "
                        "Please try again."
                    )


# ==================================================
# EMPTY STATE
# ==================================================

if not st.session_state.flashcards:

    st.html("""
    <div class="empty-state">

        <div class="empty-symbol">
            ❧
        </div>

        <div class="empty-title">
            Ready when you are.
        </div>

        <div class="empty-description">

            Your flashcards will appear here once
            you add your study material.

            <br>

            Small steps today.
            Stronger memories tomorrow.

        </div>

    </div>
    """)


# ==================================================
# INTERACTIVE REVISION MODE
# ==================================================

if st.session_state.flashcards:

    st.divider()

    section_heading(
        "Revision studio",
        "Review, recall and strengthen your understanding."
    )

    cards = st.session_state.flashcards
    total = len(cards)
    status = st.session_state.review_status

    # Ensure cards have IDs

    for i, card in enumerate(cards):

        if "id" not in card:
            card["id"] = i

    # Calculate revision statistics

    known = sum(
        status.get(card["id"]) == "known"
        for card in cards
    )

    unknown = sum(
        status.get(card["id"]) == "unknown"
        for card in cards
    )

    reviewed = known + unknown

    score = round(
        (known / total) * 100
    )


    # ==============================================
    # STATISTICS DASHBOARD
    # ==============================================

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total cards",
        total
    )

    col2.metric(
        "Mastered",
        known
    )

    col3.metric(
        "Needs practice",
        unknown
    )

    col4.metric(
        "Mastery",
        f"{score}%"
    )

    progress = reviewed / total

    st.caption(
        f"Learning progress · "
        f"{reviewed} of {total} cards reviewed"
    )

    st.progress(progress)


    # ==============================================
    # REVISION CONTROLS
    # ==============================================

    col1, col2 = st.columns(2)

    with col1:

        st.button(
            "Shuffle cards",
            use_container_width=True,
            on_click=shuffle_cards
        )

    with col2:

        st.button(
            "Restart revision",
            use_container_width=True,
            on_click=restart_revision
        )


    # ==============================================
    # CURRENT FLASHCARD
    # ==============================================

    index = min(
        st.session_state.current_card,
        total - 1
    )

    st.session_state.current_card = index

    card = cards[index]

    current_status = status.get(card["id"])

    col1, col2 = st.columns(2)

    with col1:

        st.caption(
            f"FLASHCARD {index + 1:02d} / {total:02d}"
        )

    with col2:

        if current_status == "known":

            st.caption("✓ Mastered")

        elif current_status == "unknown":

            st.caption("○ Needs practice")

        else:

            st.caption("Not reviewed")


    # ==============================================
    # STYLED FLASHCARD
    # ==============================================

    if st.session_state.show_answer:

        label = "ANSWER"
        content = card["answer"]

    else:

        label = "QUESTION"
        content = card["question"]

    st.html(f"""
    <div class="flashcard">

        <div class="flashcard-label">
            {label}
        </div>

        <div class="flashcard-text">{escape(content)}</div>

        <div style="
            margin-top: 24px;
            font-size: 12px;
            opacity: 0.6;
            letter-spacing: 1px;
        ">
            TAKE YOUR TIME. TRUST YOUR PROGRESS.
        </div>

    </div>
    """)


    # ==============================================
    # REVEAL ANSWER
    # ==============================================

    button_label = (
        "Show question"
        if st.session_state.show_answer
        else "Reveal answer"
    )

    st.button(
        button_label,
        type="primary",
        use_container_width=True,
        on_click=toggle_answer
    )


    # ==============================================
    # SELF-ASSESSMENT
    # ==============================================

    if st.session_state.show_answer:

        st.caption(
            "How well did you remember the answer?"
        )

        col1, col2 = st.columns(2)

        with col1:

            st.button(
                "○ Needs practice",
                use_container_width=True,
                on_click=review_card,
                args=(card["id"], "unknown")
            )

        with col2:

            st.button(
                "✓ I know this",
                use_container_width=True,
                on_click=review_card,
                args=(card["id"], "known")
            )


    # ==============================================
    # NAVIGATION
    # ==============================================

    col1, col2 = st.columns(2)

    with col1:

        st.button(
            "← Previous",
            disabled=index == 0,
            use_container_width=True,
            on_click=change_card,
            args=(index - 1,)
        )

    with col2:

        st.button(
            "Next →",
            disabled=index == total - 1,
            use_container_width=True,
            on_click=change_card,
            args=(index + 1,)
        )


    # ==============================================
    # REVISION RESULTS
    # ==============================================

    if reviewed == total:

        st.divider()

        if score == 100:

            result_message = (
                "Wonderful work. You have mastered "
                "every flashcard in this session."
            )

        elif score >= 70:

            result_message = (
                "You are making steady progress. "
                "Revisit the remaining cards to "
                "strengthen your understanding."
            )

        else:

            result_message = (
                "Every revision brings you closer "
                "to understanding. Keep practicing "
                "at your own pace."
            )

        st.html(f"""
        <div class="empty-state">

            <div class="empty-symbol">
                ❧
            </div>

            <div class="empty-title">
                Revision complete
            </div>

            <div style="
                font-family: Georgia, serif;
                font-size: 48px;
                color: #789378;
                margin: 15px 0;
            ">
                {score}%
            </div>

            <div class="empty-description">
                {escape(result_message)}
            </div>

        </div>
        """)


    # ==============================================
    # DOWNLOAD FLASHCARDS
    # ==============================================

    st.divider()

    section_heading(
        "Save your flashcards",
        "Keep your study material for future revision."
    )

    export_cards = [

        {
            "question": card["question"],
            "answer": card["answer"]
        }

        for card in cards

    ]


    # JSON export

    json_data = json.dumps(
        export_cards,
        indent=4,
        ensure_ascii=False
    )


    # CSV export

    csv_buffer = io.StringIO()

    writer = csv.DictWriter(
        csv_buffer,
        fieldnames=[
            "question",
            "answer"
        ]
    )

    writer.writeheader()

    # Prevent spreadsheet formula interpretation

    def safe_csv_value(value):

        if value.lstrip().startswith(
            ("=", "+", "-", "@")
        ):
            return "'" + value

        return value

    writer.writerows([
        {
            "question": safe_csv_value(item["question"]),
            "answer": safe_csv_value(item["answer"])
        }
        for item in export_cards
    ])


    # Download buttons

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "↓ Download JSON",
            data=json_data,
            file_name="flashify_flashcards.json",
            mime="application/json",
            use_container_width=True
        )

    with col2:

        st.download_button(
            "↓ Download CSV",
            data=csv_buffer.getvalue().encode("utf-8-sig"),
            file_name="flashify_flashcards.csv",
            mime="text/csv",
            use_container_width=True
        )


# ==================================================
# FOOTER
# ==================================================

st.html("""
<div class="custom-footer">

    <div style="
        font-size: 28px;
        color: #789378;
        margin-bottom: 10px;
    ">
        ❧
    </div>

    <strong>
        Flashify AI
    </strong>

    <p>
        Learn gently. Remember deeply.
    </p>

    <p style="
        font-size: 11px;
        letter-spacing: 1.5px;
        margin-top: 20px;
    ">
        DESIGNED & DEVELOPED BY RITAJA
    </p>

    <p>
        Python · Streamlit · Groq AI
    </p>

</div>
""")
