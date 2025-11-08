# Chronicle

This repository contains **Chronicle**, an AI-powered meeting assistant built with **Python**, **Gradio**, **PyTorch**, and **Ollama**. Chronicle transcribes audio from meetings and generates structured, professional **meeting minutes in Markdown**, which can be exported as **PDF** or **Word documents**. It demonstrates **AI-assisted transcription and summarization**, **text processing**, and a simple user interface design.

## Screenshots

![Chronicle Interface](assets/screenshots/chronicle_interface.png)  
*Upload meeting audio and generate professional meeting minutes through a sleek Gradio interface.*

## Demo

### 1. Upload Audio
**Prompt:**  
> Upload your meeting recording in MP3 format.

**Result:**  
![Chronicle Audio Upload](assets/screenshots/chronicle_audio.png)
*Audio is transcribed automatically using Whisper.*

### 2. Generate Minutes
**Prompt:**  
> Generate structured meeting minutes.

**Result:**  
![Chronicle Minutes Preview](assets/screenshots/chronicle_minutes.png)
*Chronicle outputs a clean Markdown summary including meeting details, discussion points, takeaways, and action items.*

### 3. Export PDF or Word
**Prompt:**  
> Download the meeting minutes as PDF or Word.

**Result:**
![Chronicle Export](assets/screenshots/chronicle_export.png)
*Download professional meeting minutes directly from the interface.*

## Project Overview

- **Genre:** AI Meeting Assistant  
- **Framework:** Gradio + Ollama + PyTorch  
- **Objective:** Convert meeting audio into clear, structured minutes  
- **Visuals:** Modern, minimal UI with Markdown preview and export options  
- **Features:** Audio transcription, Markdown generation, PDF & Word Document export  

## Features

- **Automated Transcription:** Uses Whisper to convert meeting audio to text.  
- **Structured Meeting Minutes:** Outputs organized Markdown with sections: Meeting Details, Summary, Key Discussion Points, Takeaways, and Action Items.  
- **PDF & Word Export:** Convert Markdown directly to professional documents.  
- **Ollama Integration:** Uses Llama 3.2 to generate polished meeting minutes from transcripts.  
- **Clean Gradio Interface:** Minimal UI with custom theme, icon, and responsive layout.  
- **Live Progress Feedback:** Shows transcription and generation steps in real time.  

## Controls

- **Upload Meeting Audio:** Upload MP3 recordings.  
- **Generate Minutes:** Click “Generate Minutes” to transcribe and summarize the meeting.  
- **Preview Minutes:** View the generated Markdown summary before export.  
- **Export PDF/Word:** Download the minutes in your preferred format.  

## Installation

1. **Clone the repository**  
```bash
git clone https://github.com/jordanmatsumoto/chronicle.git
```

2. **Change directory**
``` bash
cd chronicle
```

3. **Install dependencies**
``` bash
pip install -r requirements.txt
```

4. **Run the app**
``` bash
python chronicle.py
```

5. **Open the Gradio interface**  
A local URL and optional shareable public URL will appear in the console.

## How Chronicle Works

### Audio Transcription
- Uses Hugging Face `transformers.pipeline` to transcribe English audio.  
- Device-aware selection for CPU or Apple M-series GPU (MPS).  

### Meeting Minutes Generation
- Llama 3.2 model reads the transcript and produces structured Markdown minutes.  
- System prompt enforces professional, concise formatting.  

### Document Export
- Markdown is parsed and formatted into PDF using ReportLab.  
- Markdown is parsed and formatted into Word Document using `python-docx`.  

### Gradio Interface
- Allows live transcription updates, Markdown preview, and export buttons.  
- Uses a custom Monochrome theme with a project icon for a polished UI.  

## File Structure
```
chronicle/
├── assets/
│   ├── icons/
│   └── screenshots/
├── chronicle.py
├── README.md
├── requirements.txt
├── .gitignore
└── LICENSE
```