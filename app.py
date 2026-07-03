"""
app.py
------
Main Streamlit application for the Voice-Based Concept Understanding
Analyser (VBCUA).

Run with:
    streamlit run app.py
"""

import os
import time
import tempfile

import streamlit as st

from config import (
    APP_TITLE,
    APP_ICON,
    REFERENCE_CONCEPTS,
    REPORTS_DIR,
    TEMP_DIR,
)
from modules.transcription import transcribe_audio, get_word_count
from modules.semantic_analysis import evaluate_concept_understanding
from modules.audio_features import full_audio_analysis
from modules.scoring import evaluate_full_response
from modules.visualization import plot_waveform, plot_rms_energy, plot_score_breakdown
from modules.report_generator import generate_pdf_report


# ----------------------------------------------------------------------
# Page configuration
# ----------------------------------------------------------------------
st.set_page_config(page_title="VBCUA", page_icon=APP_ICON, layout="wide")

if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False


def reset_session():
    st.session_state.analysis_done = False
    for key in ["transcript", "semantic_result", "audio_result", "score_result", "audio_path", "concept"]:
        st.session_state.pop(key, None)


# ----------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------
with st.sidebar:
    st.title(APP_ICON + " VBCUA")
    st.caption("Voice-Based Concept Understanding Analyser")
    st.markdown("---")
    st.markdown(
        """
        **How it works**
        1. Choose a concept to explain
        2. Upload or record your spoken explanation
        3. Get an AI-powered evaluation of your understanding & fluency
        4. Download a full PDF report
        """
    )
    st.markdown("---")
    st.markdown("**Tech Stack**")
    st.caption("Whisper • Sentence-BERT • Librosa • Streamlit • Matplotlib • fpdf2")
    st.markdown("---")
    if st.button("🔄 Reset Session"):
        reset_session()
        st.rerun()

st.title(APP_TITLE)
st.write(
    "Evaluate how effectively you understand and explain conceptual topics "
    "through spoken communication — combining semantic analysis with speech "
    "fluency scoring."
)

# ----------------------------------------------------------------------
# Step 1: Concept selection
# ----------------------------------------------------------------------
st.subheader("1️⃣ Choose a Concept to Explain")
concept = st.selectbox("Select a concept:", list(REFERENCE_CONCEPTS.keys()))

with st.expander("📖 View reference definition (for your awareness after recording)"):
    st.info(REFERENCE_CONCEPTS[concept]["definition"])

# ----------------------------------------------------------------------
# Step 2: Audio input
# ----------------------------------------------------------------------
st.subheader("2️⃣ Provide Your Spoken Explanation")

col1, col2 = st.columns(2)
with col1:
    uploaded_file = st.file_uploader(
        "Upload an audio file (wav, mp3, m4a)", type=["wav", "mp3", "m4a", "ogg"]
    )
with col2:
    recorded_audio = st.audio_input("Or record directly in the browser")

audio_source = uploaded_file or recorded_audio

# ----------------------------------------------------------------------
# Step 3: Run analysis
# ----------------------------------------------------------------------
st.subheader("3️⃣ Run Analysis")

run_disabled = audio_source is None
if st.button("🚀 Analyze My Explanation", disabled=run_disabled, type="primary"):
    with st.spinner("Saving audio..."):
        suffix = os.path.splitext(getattr(audio_source, "name", "audio.wav"))[1] or ".wav"
        tmp_path = os.path.join(TEMP_DIR, f"input_{int(time.time())}{suffix}")
        with open(tmp_path, "wb") as f:
            f.write(audio_source.getbuffer())
        st.session_state.audio_path = tmp_path

    try:
        with st.spinner("🎧 Transcribing speech with Whisper..."):
            transcription = transcribe_audio(tmp_path)
            st.session_state.transcript = transcription["text"]

        with st.spinner("🧠 Analyzing conceptual understanding with Sentence-BERT..."):
            st.session_state.semantic_result = evaluate_concept_understanding(
                st.session_state.transcript, concept
            )

        with st.spinner("📊 Extracting audio features with Librosa..."):
            st.session_state.audio_result = full_audio_analysis(tmp_path, st.session_state.transcript)

        with st.spinner("🧮 Computing final score..."):
            st.session_state.score_result = evaluate_full_response(
                st.session_state.semantic_result, st.session_state.audio_result
            )

        st.session_state.concept = concept
        st.session_state.analysis_done = True
        st.success("Analysis complete!")

    except Exception as e:
        st.error(
            "An error occurred during analysis. Make sure all required "
            "packages are installed (see requirements.txt).\n\n"
            f"Details: {e}"
        )

# ----------------------------------------------------------------------
# Step 4: Results dashboard
# ----------------------------------------------------------------------
if st.session_state.get("analysis_done"):
    st.markdown("---")
    st.subheader("4️⃣ Evaluation Results")

    transcript = st.session_state.transcript
    semantic_result = st.session_state.semantic_result
    audio_result = st.session_state.audio_result
    score_result = st.session_state.score_result

    # --- Top-level score cards ---
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Final Score", f"{score_result['final_score']} / 100")
    m2.metric("Semantic Score", f"{score_result['semantic_score']} / 100")
    m3.metric("Fluency Score", f"{score_result['fluency_score']} / 100")
    m4.metric("Understanding Level", score_result["understanding_label"])

    label_colors = {
        "Strong Understanding": "success",
        "Moderate Understanding": "warning",
        "Poor Understanding": "error",
    }
    getattr(st, label_colors.get(score_result["understanding_label"], "info"))(
        f"**{score_result['understanding_label']}** — Final Score: {score_result['final_score']}/100"
    )

    tab1, tab2, tab3, tab4 = st.tabs(
        ["📝 Transcript", "🧠 Concept Coverage", "🎧 Fluency Metrics", "📈 Visualizations"]
    )

    with tab1:
        st.write(f"**Word count:** {get_word_count(transcript)}")
        st.write(f"**Detected language:** {audio_result.get('sample_rate') and 'auto-detected'}")
        st.text_area("Full transcript", transcript, height=200)

    with tab2:
        colA, colB = st.columns(2)
        with colA:
            st.markdown("**✅ Covered Points**")
            if semantic_result["covered_points"]:
                for p in semantic_result["covered_points"]:
                    st.write(f"- {p}")
            else:
                st.write("_None detected_")
        with colB:
            st.markdown("**❌ Missed Points**")
            if semantic_result["missed_points"]:
                for p in semantic_result["missed_points"]:
                    st.write(f"- {p}")
            else:
                st.write("_Full coverage!_")

        with st.expander("Reference definition used for comparison"):
            st.write(semantic_result["reference_definition"])

    with tab3:
        pause = audio_result["pause"]
        fillers = audio_result["fillers"]
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Duration", f"{pause['total_duration']} s")
        c2.metric("Pause Ratio", f"{pause['pause_ratio'] * 100:.1f}%")
        c3.metric("Speaking Rate", f"{audio_result['speaking_rate_wpm']} WPM")

        st.markdown("**Filler Word Usage**")
        st.write(f"Total filler words: {fillers['total_fillers']} ({fillers['filler_ratio']*100:.1f}% of words)")
        if fillers["filler_counts"]:
            st.bar_chart(fillers["filler_counts"])
        else:
            st.write("_No filler words detected — excellent clarity!_")

    with tab4:
        y = audio_result["waveform"]
        sr = audio_result["sample_rate"]

        waveform_path = os.path.join(TEMP_DIR, "waveform.png")
        rms_path = os.path.join(TEMP_DIR, "rms.png")
        score_chart_path = os.path.join(TEMP_DIR, "score_chart.png")

        fig1 = plot_waveform(y, sr, save_path=waveform_path)
        st.pyplot(fig1)

        fig2 = plot_rms_energy(audio_result["rms"]["rms_series"], sr, save_path=rms_path)
        st.pyplot(fig2)

        fig3 = plot_score_breakdown(
            score_result["semantic_score"],
            score_result["fluency_score"],
            score_result["final_score"],
            save_path=score_chart_path,
        )
        st.pyplot(fig3)

    # --- Feedback ---
    st.markdown("---")
    st.subheader("💬 AI-Generated Feedback")
    for point in score_result["feedback"]:
        st.write(point)

    # --- PDF Report ---
    st.markdown("---")
    st.subheader("📄 Download Full Report")

    if st.button("Generate PDF Report"):
        with st.spinner("Generating PDF report..."):
            report_path = os.path.join(REPORTS_DIR, f"VBCUA_Report_{int(time.time())}.pdf")
            generate_pdf_report(
                output_path=report_path,
                concept=st.session_state.concept,
                transcript=transcript,
                semantic_result=semantic_result,
                audio_result=audio_result,
                score_result=score_result,
                waveform_image_path=os.path.join(TEMP_DIR, "waveform.png"),
                score_chart_path=os.path.join(TEMP_DIR, "score_chart.png"),
            )
            with open(report_path, "rb") as f:
                st.download_button(
                    "⬇️ Download PDF Report",
                    data=f,
                    file_name=os.path.basename(report_path),
                    mime="application/pdf",
                )
