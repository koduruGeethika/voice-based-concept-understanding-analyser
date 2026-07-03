# 🎙️ Voice-Based Concept Understanding Analyser (VBCUA)

An AI-powered web application that evaluates how effectively users understand
and explain conceptual topics through spoken communication. VBCUA combines
speech-to-text transcription, semantic similarity analysis, audio feature
extraction, and intelligent scoring to assess both **conceptual
understanding** and **speech fluency**.

🔗 **Live Demo:** _[Add your deployed Streamlit app link here]_
💻 **GitHub Repository:** _[Add your GitHub repository link here]_

> Replace the two links above with your actual demo and GitHub URLs before
> sharing this project with your mentor for review.

---

## ✨ Features

- **Speech-to-Text** — Transcribes spoken explanations using OpenAI Whisper.
- **Semantic Concept Evaluation** — Compares transcripts to reference
  definitions using Sentence-BERT embeddings, identifying covered vs. missed
  key points.
- **Speech Fluency Analysis** — Detects filler words, pause ratio, and RMS
  energy using Librosa-based audio signal processing.
- **Intelligent Scoring** — Combines semantic and fluency scores into a final
  understanding score with qualitative labels (Strong / Moderate / Poor).
- **Interactive Dashboard** — Streamlit-based UI with waveform visualization,
  score breakdowns, and structured feedback.
- **PDF Report Generation** — Downloadable report with transcript, scores,
  waveform, and AI-generated feedback for progress tracking.

## 🧱 Architecture

```
vbcua/
├── app.py                     # Main Streamlit application (UI + orchestration)
├── config.py                  # Reference concepts, thresholds, constants
├── requirements.txt
├── README.md
├── modules/
│   ├── transcription.py       # Whisper speech-to-text
│   ├── semantic_analysis.py   # Sentence-BERT semantic similarity & coverage
│   ├── audio_features.py      # Librosa: RMS energy, pause ratio, fillers
│   ├── scoring.py             # Score fusion + qualitative feedback
│   ├── visualization.py       # Matplotlib waveform / chart generation
│   └── report_generator.py    # fpdf2 PDF report builder
├── assets/                    # Static assets (logos, icons, etc.)
├── sample_data/                # Sample audio / demo notes
├── temp/                       # Runtime temp files (audio, images) — gitignored
└── reports/                    # Generated PDF reports — gitignored
```

## 🧠 How It Works

1. **Choose a concept** (e.g., Machine Learning, Cloud Computing, Blockchain).
2. **Record or upload** a spoken explanation of that concept.
3. The app:
   - Transcribes your speech with **Whisper**.
   - Compares your explanation to a reference definition using
     **Sentence-BERT** cosine similarity, and checks which key points were
     covered or missed.
   - Extracts fluency features from the raw audio with **Librosa**
     (filler word ratio, pause ratio, RMS energy, speaking rate).
   - Combines both into a weighted **final score** (70% semantic, 30%
     fluency by default — configurable in `config.py`).
   - Classifies the result as **Strong / Moderate / Poor Understanding**.
4. Review results in the interactive dashboard and **download a PDF report**.

## 🛠️ Tech Stack

| Category            | Technology                     |
|---------------------|---------------------------------|
| UI / App Framework  | Streamlit                       |
| Speech-to-Text      | OpenAI Whisper                  |
| Semantic Similarity | Sentence-BERT (`sentence-transformers`) |
| Audio Processing    | Librosa, SoundFile               |
| NLP Utilities       | NLTK                             |
| Visualization       | Matplotlib                       |
| PDF Reports         | fpdf2                            |
| ML Backend          | PyTorch, Transformers            |

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd vbcua
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

> **Note:** `openai-whisper` requires `ffmpeg` to be installed on your system.
> - macOS: `brew install ffmpeg`
> - Ubuntu/Debian: `sudo apt install ffmpeg`
> - Windows: [Download from ffmpeg.org](https://ffmpeg.org/download.html)

### 4. Run the app
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## ⚙️ Configuration

Key settings can be tuned in `config.py`:
- `WHISPER_MODEL_SIZE` — tradeoff between speed and transcription accuracy.
- `SBERT_MODEL_NAME` — Sentence-BERT model used for semantic comparison.
- `REFERENCE_CONCEPTS` — add/edit concepts, definitions, and key points.
- `SEMANTIC_WEIGHT` / `FLUENCY_WEIGHT` — scoring weight balance.
- `FILLER_WORDS` — list of tracked filler words/phrases.

## 📌 Use Cases

- **Students** practicing explanations of technical concepts.
- **Interview candidates** improving verbal communication and fluency.
- **Educators** assessing conceptual understanding at scale.
- **Trainers/Researchers** studying speech patterns and comprehension.

## 🗺️ Roadmap / Future Enhancements

- Multi-language support for transcription and semantic comparison.
- User accounts and historical progress tracking.
- Sentiment/tone analysis for confidence estimation.
- Support for custom/user-defined reference concepts via the UI.

## 📄 License

This project is developed for educational purposes.

---

*Built with Python, Streamlit, and open-source AI models.*
