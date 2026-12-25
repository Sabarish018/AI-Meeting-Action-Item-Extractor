
import re
import pandas as pd
import streamlit as st
from rule_based_extractor import extract_rule_based_action_items
from gemini_extractor import extract_action_items


# ----------------------------------
# BASIC RULE-BASED FALLBACK
# ----------------------------------

def rule_based_fallback(transcript):
    return extract_rule_based_action_items(transcript)

# ----------------------------------
# STREAMLIT APPLICATION
# ----------------------------------

st.set_page_config(
    page_title="AI Meeting Action-Item Extractor",
    page_icon="📋",
    layout="wide"
)


st.title("📋 AI Meeting Action-Item Extractor")

st.markdown(
    """
    ### Turn meeting conversations into actionable tasks.

    This application uses **Google Gemini AI** to identify and
    extract important meeting action items, including:

    - **Task Owner** – Who is responsible?
    - **Task Description** – What needs to be completed?
    - **Deadline** – When should it be completed?

    It also includes a **rule-based fallback system** to support
    extraction when the AI service is unavailable.

    Upload a meeting transcript or enter the text below to get started.
    """
)

st.divider()

st.subheader("1. Provide Meeting Transcript")


st.subheader("1. Upload or Enter Meeting Transcript")

st.caption(
    "Choose a .txt file or paste your meeting conversation below."
)

uploaded_file = st.file_uploader(
    "📁 Choose a meeting transcript",
    type=["txt"],
    help="Upload a plain text (.txt) meeting transcript."
)

transcript_text = st.text_area(
    "📝 Or paste your meeting transcript",
    height=250,
    placeholder=(
        "Manager: We need to complete the project by December 30.\n"
        "Arun: I will prepare the project documentation."
    )
)

# Use uploaded file when provided
transcript = transcript_text

if uploaded_file is not None:
    transcript = uploaded_file.getvalue().decode("utf-8-sig")
    st.success("Transcript file uploaded successfully.")

st.divider()

st.subheader("2. Extract Action Items")


# STORE RESULTS IN SESSION STATE
if "action_items_df" not in st.session_state:
    st.session_state.action_items_df = None

if "extraction_method" not in st.session_state:
    st.session_state.extraction_method = ""

# EXTRACT ACTION ITEMS
if st.button("🚀 Extract Action Items", type="primary"):

    if not transcript.strip():
        st.warning("Please upload or enter a meeting transcript.")

    else:
        st.session_state.action_items_df = None
        st.session_state.extraction_method = ""

        with st.spinner("Processing meeting transcript..."):

            try:
                results = extract_action_items(transcript)

                if not isinstance(results, list):
                    raise ValueError("Unexpected Gemini response format.")

                extraction_method = "Gemini AI"

            except Exception:
                st.warning(
                    "Gemini is currently unavailable. "
                    "Using the rule-based fallback."
                )

                results = rule_based_fallback(transcript)
                extraction_method = "Rule-based fallback"

        if results:
            cleaned_results = []

            for item in results:
                cleaned_results.append({
                    "Owner": item.get("Owner", "Not specified"),
                    "Task": item.get("Task", "Not specified"),
                    "Deadline": item.get("Deadline", "Not specified")
                })

            st.session_state.action_items_df = pd.DataFrame(cleaned_results)
            st.session_state.extraction_method = extraction_method

        else:
            st.warning("No action items were identified.")

# DISPLAY SAVED RESULTS
if st.session_state.action_items_df is not None:

    df = st.session_state.action_items_df

    st.success(
        f"Extraction completed using {st.session_state.extraction_method}!"
    )

    st.subheader("3. Extracted Action Items")

    def highlight_missing(value):
        if str(value).strip().lower() == "not specified":
            return "background-color: #ffe0e0; color: #9b0000"
        return ""

    st.dataframe(
        df.style.map(
            highlight_missing,
            subset=["Owner", "Deadline"]
        ),
        use_container_width=True,
        hide_index=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Action Items", len(df))

    with col2:
        missing_owners = (
            df["Owner"].str.lower() == "not specified"
        ).sum()
        st.metric("Missing Owners", int(missing_owners))

    with col3:
        missing_deadlines = (
            df["Deadline"].str.lower() == "not specified"
        ).sum()
        st.metric("Missing Deadlines", int(missing_deadlines))

    st.subheader("4. Download Results")

    csv_data = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="📥 Download CSV",
        data=csv_data,
        file_name="meeting_action_items.csv",
        mime="text/csv"
    )

st.caption(
    "AI Meeting Action-Item Extractor | Minor Project"
)
