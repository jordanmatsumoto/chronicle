from IPython.display import Markdown, display
import torch
import gradio as gr
import base64
from transformers import pipeline
import ollama
import tempfile
import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from docx import Document
from markdown import markdown
from bs4 import BeautifulSoup

# Set constants
OLLAMA_MODEL = "llama3.2"

# Device selection for Mac M4
device = torch.device("mps") if torch.backends.mps.is_built() else torch.device("cpu")

# Initialize Whisper pipeline for English speech recognition
pipe = pipeline(
    "automatic-speech-recognition",
    model="openai/whisper-medium.en",
    dtype=torch.float32,
    device=device,
    return_timestamps=True
)

# System prompt for meeting minutes generation
system_message = """
You are an AI meeting assistant that converts transcripts into structured, professional meeting minutes.

Always use the following format in clean Markdown (no code blocks):

# Meeting Minutes

## Meeting Details
• Date: [Insert Date]
• Attendees: [Insert Names]
• Purpose: [Brief meeting purpose]

## Summary
[Provide a concise paragraph summarizing the meeting’s overall purpose and tone.]

## Key Discussion Points
• [List the main topics, decisions, or ideas discussed clearly and succinctly.]

## Takeaways
• [Summarize the main insights or lessons from the meeting.]

## Action Items
• [List any follow-up actions with owners and deadlines, or write “None assigned at this time.”]

Guidelines:
- Write in neutral, concise business language.
- Always include all five sections in this order.
- Never include unnecessary preamble, markdown fences, or explanations.
- Do not wrap content in code blocks.
"""

def save_to_pdf(text):
    """Convert Markdown meeting minutes to formatted PDF and return the file path."""
    temp_dir = tempfile.mkdtemp()
    pdf_path = os.path.join(temp_dir, "meeting_minutes.pdf")

    html = markdown(text)
    soup = BeautifulSoup(html, "html.parser")

    doc = SimpleDocTemplate(pdf_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    for element in soup:
        if element.name == "h1":
            story.append(Paragraph(f"<b>{element.text}</b>", styles["Heading1"]))
            story.append(Spacer(1, 10))
        elif element.name == "h2":
            story.append(Paragraph(f"<b>{element.text}</b>", styles["Heading2"]))
            story.append(Spacer(1, 8))
        elif element.name == "h3":
            story.append(Paragraph(f"<b>{element.text}</b>", styles["Heading3"]))
            story.append(Spacer(1, 6))
        elif element.name == "p":
            story.append(Paragraph(element.text, styles["Normal"]))
            story.append(Spacer(1, 6))
        elif element.name == "ul":
            for li in element.find_all("li"):
                story.append(Paragraph(f"• {li.text}", styles["Normal"]))
            story.append(Spacer(1, 6))
        elif element.name == "ol":
            for i, li in enumerate(element.find_all("li"), start=1):
                story.append(Paragraph(f"{i}. {li.text}", styles["Normal"]))
            story.append(Spacer(1, 6))

    doc.build(story)
    return pdf_path

def save_to_docx(text):
    """Convert Markdown meeting minutes to formatted docx and return the file path."""
    temp_dir = tempfile.mkdtemp()
    docx_path = os.path.join(temp_dir, "meeting_minutes.docx")

    html = markdown(text)
    soup = BeautifulSoup(html, "html.parser")

    doc = Document()

    for element in soup:
        if element.name == "h1":
            doc.add_heading(element.text, level=1)
        elif element.name == "h2":
            doc.add_heading(element.text, level=2)
        elif element.name == "h3":
            doc.add_heading(element.text, level=3)
        elif element.name == "p":
            # Skip empty or redundant lines
            if element.text.strip():
                doc.add_paragraph(element.text)
        elif element.name == "ul":
            for li in element.find_all("li"):
                doc.add_paragraph(li.text, style="List Bullet")
        elif element.name == "ol":
            for li in element.find_all("li"):
                doc.add_paragraph(li.text, style="List Number")

    doc.save(docx_path)
    return docx_path

def generate_meeting_minutes(audio_path):
    """Generate meeting minutes from an audio file using Ollama."""
    yield "Transcribing audio...", None
    
    # Transcribe audio
    transcription_result = pipe(audio_path)
    transcript_text = transcription_result["text"]

    yield "Generating meeting minutes...", None

    # Prepare messages for Ollama
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": f"Write meeting minutes in markdown from the transcript below:\n{transcript_text}"}
    ]

    response_text = ""
    for chunk in ollama.chat(model=OLLAMA_MODEL, messages=messages, stream=True):
        response_text += chunk.message.content or ""
        yield response_text, None  # live updates

    # Final yield: completed markdown
    yield response_text, response_text  # second output stores text in state


def export_pdf(markdown_text):
    """Export the stored summary as a PDF."""
    if not markdown_text:
        return gr.update(visible=False)
    pdf_path = save_to_pdf(markdown_text)
    return gr.update(value=pdf_path, visible=True)

def export_docx(markdown_text):
    """Export the stored summary as a Word Document."""
    if not markdown_text:
        return gr.update(visible=False)
    docx_path = save_to_docx(markdown_text)
    return gr.update(value=docx_path, visible=True)


# Create the Gradio UI
with open("assets/icons/chronicle_icon.png", "rb") as f:
    icon_b64 = base64.b64encode(f.read()).decode()

theme = gr.themes.Monochrome(
).set(
    body_background_fill="#f8fafc",
    block_border_width="2px",
    block_shadow="0 2px 12px rgba(0,0,0,0.08)"
)

with gr.Blocks(theme=theme, title="Chronicle") as ui:

    with gr.Row():
        gr.Markdown(
            f"""
            <div style="
                display:flex;
                flex-direction:column;
                align-items:center;
                justify-content:center;
            ">
                <div style="
                    background:#f8fafc;
                    padding:0.5em;
                    border-radius:12px;
                    display:flex;
                    justify-content:center;
                    align-items:center;
                ">
                    <img src="data:image/png;base64,{icon_b64}" width="150" height="150" style="display:block;"/>
                </div>
                <p style="font-size:1.5em; color:#000000; text-align:center; margin:0.5em 0 0 0;">
                    Every Meeting, Clearly Summarized.
                </p>
            </div>
            """,
            elem_id="title"
        )

    audio_input = gr.Audio(label="Upload Meeting Audio", type="filepath")
    generate_button = gr.Button("Generate Minutes", variant="primary")

    output_text = gr.Markdown(label="Meeting Minutes Preview")
    stored_markdown = gr.State()

    # Export buttons
    with gr.Row():
        export_pdf_button = gr.Button("Download PDF", variant="primary", interactive=False)
        export_docx_button = gr.Button("Download Word Document", variant="primary", interactive=False)

    download_file = gr.File(label="Download File", visible=False)

    # Connect functions
    generate_button.click(
        fn=generate_meeting_minutes,
        inputs=audio_input,
        outputs=[output_text, stored_markdown]
    ).then(
        fn=lambda _: [gr.update(interactive=True), gr.update(interactive=True)],
        inputs=stored_markdown,
        outputs=[export_pdf_button, export_docx_button]
    )

    export_pdf_button.click(
        fn=export_pdf,
        inputs=stored_markdown,
        outputs=download_file
    )

    export_docx_button.click(
        fn=export_docx,
        inputs=stored_markdown,
        outputs=download_file
    )

    # Footer
    gr.Markdown(
        """
        <p style='text-align:center; font-size:1em; color:#000000; margin-top:2em;'>
        © 2025 Chronicle — Built by Jordan Matsumoto with Ollama & Gradio
        </p>
        """
    )

ui.launch(share=True, inbrowser=True)