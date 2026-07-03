"""
report_generator.py
--------------------
Generates a structured PDF evaluation report summarizing the transcript,
semantic analysis, fluency metrics, waveform visualization, and final
scoring/feedback for a VBCUA session.
"""

import os
from datetime import datetime
from fpdf import FPDF


class VBCUAReport(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(30, 30, 30)
        self.cell(0, 10, "Voice-Based Concept Understanding Analyser", ln=True, align="C")
        self.set_font("Helvetica", "", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 6, "Evaluation Report", ln=True, align="C")
        self.ln(4)
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def section_title(self, title: str):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(20, 40, 90)
        self.cell(0, 8, title, ln=True)
        self.set_text_color(0, 0, 0)
        self.ln(1)

    def body_text(self, text: str):
        self.set_font("Helvetica", "", 10)
        self.multi_cell(0, 6, text)
        self.ln(1)


def _safe_text(text: str) -> str:
    """FPDF's core fonts only support latin-1; strip unsupported characters."""
    return text.encode("latin-1", "ignore").decode("latin-1")


def generate_pdf_report(
    output_path: str,
    concept: str,
    transcript: str,
    semantic_result: dict,
    audio_result: dict,
    score_result: dict,
    waveform_image_path: str = None,
    score_chart_path: str = None,
) -> str:
    """
    Builds the full PDF report and saves it to `output_path`.

    Returns the path to the generated PDF.
    """
    pdf = VBCUAReport()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    # --- Metadata ---
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 6, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True)
    pdf.cell(0, 6, f"Concept Evaluated: {concept}", ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)

    # --- Overall Score ---
    pdf.section_title("Overall Result")
    pdf.set_font("Helvetica", "B", 20)
    label = score_result["understanding_label"]
    color_map = {
        "Strong Understanding": (47, 158, 68),
        "Moderate Understanding": (240, 170, 20),
        "Poor Understanding": (220, 60, 60),
    }
    r, g, b = color_map.get(label, (0, 0, 0))
    pdf.set_text_color(r, g, b)
    pdf.cell(0, 12, f"{score_result['final_score']} / 100  -  {label}", ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Semantic Understanding Score: {score_result['semantic_score']} / 100", ln=True)
    pdf.cell(0, 6, f"Speech Fluency Score: {score_result['fluency_score']} / 100", ln=True)
    pdf.ln(3)

    # --- Score breakdown chart ---
    if score_chart_path and os.path.exists(score_chart_path):
        pdf.image(score_chart_path, w=120)
        pdf.ln(4)

    # --- Transcript ---
    pdf.section_title("Transcribed Explanation")
    pdf.body_text(_safe_text(transcript) if transcript.strip() else "(No speech detected)")
    pdf.ln(2)

    # --- Semantic Analysis ---
    pdf.section_title("Semantic Concept Analysis")
    covered = semantic_result.get("covered_points", [])
    missed = semantic_result.get("missed_points", [])
    pdf.body_text(
        f"Reference Definition:\n{_safe_text(semantic_result.get('reference_definition', ''))}"
    )
    pdf.body_text("Key Points Covered: " + (_safe_text(", ".join(covered)) if covered else "None detected"))
    pdf.body_text("Key Points Missed: " + (_safe_text(", ".join(missed)) if missed else "None - full coverage!"))
    pdf.ln(2)

    # --- Fluency Analysis ---
    pdf.section_title("Speech Fluency Analysis")
    fillers = audio_result["fillers"]
    pause = audio_result["pause"]
    pdf.body_text(
        f"Total Duration: {pause['total_duration']} sec | "
        f"Voiced Duration: {pause['voiced_duration']} sec | "
        f"Pause Ratio: {pause['pause_ratio'] * 100:.1f}%\n"
        f"Speaking Rate: {audio_result['speaking_rate_wpm']} words/min\n"
        f"Filler Words Detected: {fillers['total_fillers']} "
        f"({fillers['filler_ratio'] * 100:.1f}% of words)"
    )
    if fillers["filler_counts"]:
        breakdown = ", ".join([f"{k}: {v}" for k, v in fillers["filler_counts"].items()])
        pdf.body_text(f"Filler Word Breakdown: {_safe_text(breakdown)}")
    pdf.ln(2)

    # --- Waveform ---
    if waveform_image_path and os.path.exists(waveform_image_path):
        pdf.section_title("Waveform Visualization")
        pdf.image(waveform_image_path, w=170)
        pdf.ln(2)

    # --- Feedback ---
    pdf.add_page()
    pdf.section_title("AI-Generated Feedback & Recommendations")
    for point in score_result["feedback"]:
        pdf.body_text(f"- {_safe_text(point)}")

    pdf.output(output_path)
    return output_path
