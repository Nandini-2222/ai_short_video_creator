# AI Short Video Creator - STEM Educational Animation

## Project Overview

An automated short-form video generation platform combining
AI-assisted research, adaptive educational planning,
computational animation and narration-driven video production.

## Production Modes

- Original AI Video Generation
- STEM Educational Animation

## Application Modules

- Dashboard
- Trending
- Research
- Story Planner
- Script Generator
- SEO Optimizer
- Thumbnail Creator
- Voice Creator
- Video Creator
- Analytics
- History
- Settings

## Main Contributions

- Research-grounded educational scene planning
- Structured script generation and validation
- Deterministic content recovery
- Automatic visual routing
- Scientific and computational animations
- Generalized dynamic STEM visualizations
- Narration-driven duration management
- Multiple thumbnail generation methods
- Integration with the original creator studio

## Technology Stack

Python, Streamlit, Qwen 2.5 3B, Ollama, Manim,
NumPy, SciPy, spaCy, FLUX, pyttsx3, FFmpeg,
FFprobe, MoviePy and Pillow.

## Installation

Recommended Python version: 3.11

Create a virtual environment:

    python -m venv manim_venv

Activate on Windows:

    .\manim_venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt
    python -m spacy download en_core_web_sm

Install FFmpeg and ensure ffmpeg and ffprobe
are available in PATH.

Install Ollama and download the language model:

    ollama pull qwen2.5:3b

Configure the required API credentials locally.
Do not commit API keys to GitHub.

## Run Application

    streamlit run app.py

## Experimental Evaluation

The project was evaluated using 16 selected STEM topics
covering scientific simulations, computational animations,
mathematical diagrams and generalized dynamic visualizations.

Final videos and thumbnails were generated for all 16
selected topics, including runs requiring retries.

## Limitations

Dedicated scientific animations depend on supported models.
Other topics may use generalized dynamic visualization.
Human review is required for factual accuracy and
educational reliability.

Generated media, private credentials, virtual environments
and temporary development backups are excluded from Git.
