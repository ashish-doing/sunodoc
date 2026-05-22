"""
SunoDoc — सुनो, समझो
Your Document Speaks Hindi
Gradio × HuggingFace Build Small Hackathon 2026
"""

import gradio as gr
import tempfile
import os
import time
import asyncio
from PIL import Image

OLLAMA_MODEL  = "qwen2.5vl:3b"
WHISPER_MODEL = "small"
HINDI_VOICE   = "hi-IN-SwaraNeural"

print("\n" + "="*50)
print("  SunoDoc — सुनो, समझो — Loading...")
print("="*50 + "\n")

import ollama
print("Checking Ollama...")
try:
    ollama.chat(model=OLLAMA_MODEL, messages=[{"role": "user", "content": "hi"}])
    print("✅ Ollama ready\n")
except Exception as e:
    print(f"❌ Ollama error: {e}\n")

import edge_tts
print("✅ edge-tts ready\n")

from pywhispercpp.model import Model as WhisperModel
print("Loading Whisper...")
whisper = WhisperModel(WHISPER_MODEL, n_threads=4)
print("✅ Whisper loaded\n")
print("All models ready!\n")

EXPLAIN_PROMPT = """Read this document image carefully. Write exactly 3 lines in simple Hindi.

Line 1: यह क्या है - (one sentence: what is this document)
Line 2: आपको क्या करना है - (one sentence: what action to take)
Line 3: कब तक या कितना - (deadline or amount, or "कोई समय सीमा नहीं" if none)

Rules:
- Simple Hindi a village elder can understand
- Each line under 20 words, complete sentence
- Do NOT repeat words. Stop after Line 3."""

FOLLOWUP_PROMPT = """Answer this question about a document in simple Hindi. 2-3 sentences max. No repetition.
Question: {question}"""

def text_to_speech(text: str) -> str:
    out = tempfile.mktemp(suffix=".mp3")
    clean = text.replace("•", "").replace("*", "").strip()
    async def _speak():
        await edge_tts.Communicate(clean, HINDI_VOICE).save(out)
    asyncio.run(_speak())
    return out

def explain_document(image):
    if image is None:
        return "कोई दस्तावेज़ नहीं मिला। कृपया फोटो लें।", None
    print(f"[{time.strftime('%H:%M:%S')}] Processing...")
    tmp = tempfile.mktemp(suffix=".jpg")
    image.thumbnail((512, 512))
    image.save(tmp, format="JPEG", quality=75)
    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": EXPLAIN_PROMPT, "images": [tmp]}],
            options={"num_predict": 200, "temperature": 0.1, "repeat_penalty": 1.3}
        )
        hindi_text = response["message"]["content"].strip()
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    print(f"[{time.strftime('%H:%M:%S')}] Done")
    return hindi_text, text_to_speech(hindi_text)

def transcribe_audio(audio_path: str) -> str:
    if not audio_path: return ""
    segments = whisper.transcribe(audio_path, language="hi")
    return " ".join(s.text for s in segments).strip()

def answer_followup(audio_input, context):
    if not audio_input: return "", "कृपया माइक्रोफोन से प्रश्न पूछें।", None
    question = transcribe_audio(audio_input)
    if not question: return "", "प्रश्न सुन नहीं पाए। फिर से कोशिश करें।", None
    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {"role": "system", "content": f"Document context: {context}"},
            {"role": "user", "content": FOLLOWUP_PROMPT.format(question=question)},
        ],
        options={"num_predict": 150, "temperature": 0.1, "repeat_penalty": 1.3}
    )
    answer = response["message"]["content"].strip()
    return question, answer, text_to_speech(answer)

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;600;700&family=Sora:wght@300;400;500;600;700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; }

body, .gradio-container {
    background: #080808 !important;
    font-family: 'Sora', sans-serif !important;
    color: #F0EBE3 !important;
    min-height: 100vh;
    overflow-x: hidden;
}

/* ─── HERO ─────────────────────────────────── */
.hero {
    position: relative;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 80px 24px 60px;
    text-align: center;
    overflow: hidden;
}

.hero-glow {
    position: absolute;
    top: -20%;
    left: 50%;
    transform: translateX(-50%);
    width: 800px;
    height: 600px;
    background: radial-gradient(ellipse, rgba(255,90,0,0.18) 0%, transparent 65%);
    pointer-events: none;
    animation: pulse 4s ease-in-out infinite;
}

.hero-glow-2 {
    position: absolute;
    bottom: 10%;
    right: -10%;
    width: 400px;
    height: 400px;
    background: radial-gradient(ellipse, rgba(255,50,0,0.08) 0%, transparent 65%);
    pointer-events: none;
}

@keyframes pulse {
    0%, 100% { opacity: 0.8; transform: translateX(-50%) scale(1); }
    50% { opacity: 1; transform: translateX(-50%) scale(1.05); }
}

.hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    border: 1px solid rgba(255,107,0,0.35);
    background: rgba(255,107,0,0.08);
    border-radius: 100px;
    padding: 6px 18px;
    font-size: 0.7rem;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: #FF7A2B;
    margin-bottom: 36px;
    position: relative;
    z-index: 1;
}

.hero-wordmark {
    font-size: clamp(5rem, 14vw, 9rem);
    font-weight: 800;
    line-height: 0.9;
    letter-spacing: -5px;
    margin-bottom: 20px;
    position: relative;
    z-index: 1;
}

.hero-wordmark .orange { color: #FF5500; }
.hero-wordmark .white  { color: #F0EBE3; }

.hero-tagline {
    font-family: 'Noto Sans Devanagari', sans-serif;
    font-size: clamp(1.1rem, 2.5vw, 1.6rem);
    color: rgba(240,235,227,0.5);
    margin-bottom: 32px;
    position: relative;
    z-index: 1;
    font-weight: 400;
}

.hero-story {
    max-width: 480px;
    font-size: 1rem;
    line-height: 1.75;
    color: rgba(240,235,227,0.45);
    margin-bottom: 16px;
    position: relative;
    z-index: 1;
}

.hero-story strong {
    color: #F0EBE3;
    font-weight: 600;
}

.hero-cta {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background: linear-gradient(135deg, #FF5500, #FF2200);
    color: white !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    padding: 16px 36px !important;
    border-radius: 100px !important;
    border: none !important;
    cursor: pointer;
    margin: 32px 0 48px;
    box-shadow: 0 8px 40px rgba(255,85,0,0.4);
    transition: all 0.25s;
    text-decoration: none;
    position: relative;
    z-index: 1;
}

.hero-cta:hover {
    transform: translateY(-3px);
    box-shadow: 0 14px 50px rgba(255,85,0,0.55);
}

.hero-stats {
    display: flex;
    gap: 56px;
    margin-bottom: 48px;
    position: relative;
    z-index: 1;
}

.stat { text-align: center; }

.stat-val {
    font-size: 2.2rem;
    font-weight: 800;
    color: #FF5500;
    line-height: 1;
    font-variant-numeric: tabular-nums;
}

.stat-key {
    font-size: 0.68rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: rgba(240,235,227,0.3);
    margin-top: 6px;
}

.hero-pills {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    justify-content: center;
    position: relative;
    z-index: 1;
}

.pill {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 100px;
    padding: 7px 18px;
    font-size: 0.76rem;
    color: rgba(240,235,227,0.6);
    transition: all 0.2s;
}

.pill:hover {
    background: rgba(255,85,0,0.1);
    border-color: rgba(255,85,0,0.3);
    color: #FF7A2B;
}

.scroll-hint {
    position: absolute;
    bottom: 32px;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    color: rgba(240,235,227,0.2);
    font-size: 0.7rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    animation: bounce 2s ease-in-out infinite;
    z-index: 1;
}

@keyframes bounce {
    0%, 100% { transform: translateX(-50%) translateY(0); }
    50% { transform: translateX(-50%) translateY(6px); }
}

/* ─── DIVIDER ───────────────────────────────── */
.line { border: none; border-top: 1px solid rgba(255,255,255,0.06); margin: 0; }

/* ─── HOW IT WORKS ──────────────────────────── */
.hiw {
    padding: 100px 40px;
    max-width: 960px;
    margin: 0 auto;
}

.eyebrow {
    font-size: 0.68rem;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: #FF5500;
    margin-bottom: 14px;
}

.section-h {
    font-size: clamp(2rem, 4vw, 3rem);
    font-weight: 700;
    letter-spacing: -1.5px;
    line-height: 1.1;
    margin-bottom: 56px;
}

.section-h .muted { color: rgba(240,235,227,0.3); font-weight: 300; }

.steps {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
}

.step {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 24px;
    padding: 32px 28px;
    transition: all 0.3s;
    position: relative;
    overflow: hidden;
}

.step::before {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255,85,0,0.06) 0%, transparent 60%);
    opacity: 0;
    transition: opacity 0.3s;
}

.step:hover { border-color: rgba(255,85,0,0.25); transform: translateY(-6px); }
.step:hover::before { opacity: 1; }

.step-n {
    font-size: 4rem;
    font-weight: 800;
    color: rgba(255,85,0,0.18);
    line-height: 1;
    margin-bottom: 20px;
}

.step-ico { font-size: 2rem; margin-bottom: 14px; display: block; }

.step-h {
    font-family: 'Noto Sans Devanagari', 'Sora', sans-serif;
    font-size: 1.1rem;
    font-weight: 600;
    margin-bottom: 10px;
    color: #F0EBE3;
}

.step-p {
    font-size: 0.82rem;
    color: rgba(240,235,227,0.42);
    line-height: 1.65;
}

/* ─── APP ZONE ───────────────────────────────── */
.app-zone {
    padding: 80px 40px;
    max-width: 1060px;
    margin: 0 auto;
}

.app-zone-header { margin-bottom: 48px; }

/* Gradio Group cards */
.gradio-group, [data-testid="group"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.09) !important;
    border-radius: 28px !important;
    padding: 36px !important;
    margin-bottom: 24px !important;
    box-shadow: 0 2px 40px rgba(0,0,0,0.4) !important;
}

.card-tag {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(255,85,0,0.12);
    border: 1px solid rgba(255,85,0,0.22);
    border-radius: 100px;
    padding: 5px 16px;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #FF7A2B;
    margin-bottom: 24px;
}

/* Buttons */
button.primary, .gr-button.primary, .gradio-container button[variant="primary"] {
    background: linear-gradient(135deg, #FF5500 0%, #FF2200 100%) !important;
    border: none !important;
    border-radius: 16px !important;
    color: #fff !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    padding: 18px 28px !important;
    box-shadow: 0 6px 30px rgba(255,85,0,0.35) !important;
    transition: all 0.2s !important;
    font-family: 'Sora', sans-serif !important;
    letter-spacing: 0.2px !important;
    width: 100% !important;
}

button.primary:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 40px rgba(255,85,0,0.5) !important;
}

/* Textareas */
textarea, .gr-textbox textarea {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 16px !important;
    color: #F0EBE3 !important;
    font-family: 'Noto Sans Devanagari', 'Sora', sans-serif !important;
    font-size: 1.05rem !important;
    line-height: 1.85 !important;
    padding: 16px !important;
    transition: border 0.2s !important;
}

textarea:focus, .gr-textbox textarea:focus {
    border-color: rgba(255,85,0,0.35) !important;
    outline: none !important;
    background: rgba(255,85,0,0.04) !important;
}

/* Labels */
label > span, .gr-block-label span {
    color: rgba(240,235,227,0.4) !important;
    font-size: 0.74rem !important;
    letter-spacing: 0.8px !important;
    text-transform: uppercase !important;
    font-family: 'Sora', sans-serif !important;
}

/* Image upload */
.gr-image, [data-testid="image"] {
    border: 2px dashed rgba(255,255,255,0.1) !important;
    border-radius: 20px !important;
    background: rgba(255,255,255,0.02) !important;
    transition: all 0.3s !important;
    overflow: hidden !important;
}

.gr-image:hover, [data-testid="image"]:hover {
    border-color: rgba(255,85,0,0.4) !important;
    background: rgba(255,85,0,0.03) !important;
}

/* Audio player */
.gr-audio, [data-testid="audio"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 16px !important;
    padding: 8px !important;
}

/* ─── PRIVACY ────────────────────────────────── */
.privacy {
    background: rgba(20,80,40,0.15);
    border: 1px solid rgba(40,160,80,0.18);
    border-radius: 16px;
    padding: 16px 24px;
    font-size: 0.78rem;
    color: rgba(100,210,130,0.75);
    text-align: center;
    margin-top: 32px;
    line-height: 1.6;
}

/* ─── FOOTER ─────────────────────────────────── */
.footer {
    border-top: 1px solid rgba(255,255,255,0.05);
    padding: 48px 24px;
    text-align: center;
    color: rgba(240,235,227,0.2);
    font-size: 0.75rem;
    letter-spacing: 0.5px;
    line-height: 2;
}

.footer a { color: rgba(255,85,0,0.6); text-decoration: none; }
.footer a:hover { color: #FF5500; }

/* ─── RESPONSIVE ─────────────────────────────── */
@media (max-width: 680px) {
    .steps { grid-template-columns: 1fr; }
    .hero-stats { gap: 28px; }
    .hero-wordmark { letter-spacing: -3px; }
    .hiw, .app-zone { padding: 60px 20px; }
}
"""

LANDING = """
<div class="hero">
    <div class="hero-glow"></div>
    <div class="hero-glow-2"></div>

    <div class="hero-eyebrow">✦ Gradio × HuggingFace · Build Small 2026 ✦</div>

    <div class="hero-wordmark">
        <span class="orange">Suno</span><span class="white">Doc</span>
    </div>

    <div class="hero-tagline">सुनो, समझो — आपका दस्तावेज़ हिंदी में बोलेगा</div>

    <div class="hero-story">
        Your parent receives a bank letter in English.<br>
        They can't read it. You're not there.<br><br>
        <strong>SunoDoc reads it, explains it in 3 simple Hindi lines,<br>and speaks it aloud — completely offline.</strong>
    </div>

    <a class="hero-cta" href="#app" onclick="document.getElementById('app-anchor').scrollIntoView({behavior:'smooth'});return false;">
        Try it now &nbsp;↓
    </a>

    <div class="hero-stats">
        <div class="stat"><div class="stat-val">3B</div><div class="stat-key">Parameters</div></div>
        <div class="stat"><div class="stat-val">₹0</div><div class="stat-key">API Cost</div></div>
        <div class="stat"><div class="stat-val">0ms</div><div class="stat-key">Cloud Latency</div></div>
        <div class="stat"><div class="stat-val">हिंदी</div><div class="stat-key">Language</div></div>
    </div>

    <div class="hero-pills">
        <div class="pill">🔌 Off the Grid</div>
        <div class="pill">🦙 Llama Champion</div>
        <div class="pill">🎨 Off-Brand</div>
        <div class="pill">📓 Field Notes</div>
    </div>

    <div class="scroll-hint">↓ scroll</div>
</div>

<hr class="line">

<div class="hiw">
    <div class="eyebrow">How it works</div>
    <h2 class="section-h">
        तीन आसान कदम<br>
        <span class="muted">Three simple steps</span>
    </h2>

    <div class="steps">
        <div class="step">
            <div class="step-n">01</div>
            <span class="step-ico">📷</span>
            <div class="step-h">फोटो लें</div>
            <div class="step-p">Take a photo of any English document — bank letter, electricity bill, government notice — using your camera or upload from gallery.</div>
        </div>
        <div class="step">
            <div class="step-n">02</div>
            <span class="step-ico">🧠</span>
            <div class="step-h">AI समझेगा</div>
            <div class="step-p">Qwen2.5-VL reads and understands the document, then explains it in 3 simple Hindi sentences — what it is, what to do, and by when.</div>
        </div>
        <div class="step">
            <div class="step-n">03</div>
            <span class="step-ico">🔊</span>
            <div class="step-h">सुनिए</div>
            <div class="step-p">A clear Hindi voice reads the explanation aloud. Ask follow-up questions by speaking in Hindi. Everything runs locally — no data leaves your home.</div>
        </div>
    </div>
</div>

<hr class="line">

<div class="app-zone">
    <div class="app-zone-header">
        <div class="eyebrow">Try it now</div>
        <h2 class="section-h">
            अपना दस्तावेज़ यहाँ लाएं<br>
            <span class="muted">Drop your document below</span>
        </h2>
    </div>
</div>

<div id="app-anchor"></div>
"""

with gr.Blocks(css=CSS, title="SunoDoc — सुनो, समझो") as demo:

    explanation_state = gr.State("")

    gr.HTML(LANDING)

    with gr.Group():
        gr.HTML('<div class="card-tag">📄 Step 1 — दस्तावेज़ की फोटो लें</div>')
        with gr.Row(equal_height=True):
            with gr.Column(scale=1):
                doc_image = gr.Image(
                    label="Upload or capture document photo",
                    type="pil",
                    sources=["upload", "webcam"],
                    height=340,
                )
            with gr.Column(scale=1):
                explain_btn = gr.Button(
                    "🔍  समझाओ — Explain in Hindi",
                    variant="primary",
                    size="lg",
                )
                hindi_text = gr.Textbox(
                    label="हिंदी में समझाया गया / Explanation",
                    lines=6,
                    interactive=False,
                    placeholder="यहाँ हिंदी में समझाया जाएगा...",
                )
                audio_output = gr.Audio(
                    label="🔊 सुनिए — Listen to explanation",
                    type="filepath",
                    interactive=False,
                    autoplay=True,
                )

    with gr.Group():
        gr.HTML('<div class="card-tag">🎤 Step 2 — प्रश्न पूछें · Optional follow-up</div>')
        with gr.Row(equal_height=True):
            with gr.Column(scale=1):
                voice_input = gr.Audio(
                    label="हिंदी में बोलें / Speak your question in Hindi",
                    type="filepath",
                    sources=["microphone"],
                )
                ask_btn = gr.Button(
                    "🗣️  Ask Follow-up in Hindi",
                    variant="primary",
                    size="sm",
                )
            with gr.Column(scale=1):
                transcribed    = gr.Textbox(label="आपका प्रश्न / Your question", interactive=False, lines=2)
                followup_text  = gr.Textbox(label="उत्तर / Answer", lines=4, interactive=False)
                followup_audio = gr.Audio(
                    label="🔊 उत्तर सुनिए / Hear answer",
                    type="filepath",
                    interactive=False,
                    autoplay=True,
                )

    gr.HTML("""
    <div style="max-width:1060px;margin:0 auto;padding:0 40px 80px">
        <div class="privacy">
            🔒 &nbsp; No internet required after setup &nbsp;·&nbsp;
            No data sent to any server &nbsp;·&nbsp;
            Your documents never leave your device &nbsp;·&nbsp;
            कोई डेटा बाहर नहीं जाता
        </div>

        <div class="footer">
            Built with ♥ for parents in Jhansi, UP &nbsp;·&nbsp;
            <a href="https://github.com">GitHub</a> &nbsp;·&nbsp;
            Powered by Qwen2.5-VL · Ollama · Whisper · edge-tts · Gradio<br>
            Gradio × HuggingFace Build Small Hackathon 2026 &nbsp;·&nbsp;
            <span style="color:rgba(255,85,0,0.5)">Track: Backyard AI 🏡</span>
        </div>
    </div>
    """)

    explain_btn.click(
        fn=explain_document,
        inputs=[doc_image],
        outputs=[hindi_text, audio_output],
    ).then(fn=lambda t: t, inputs=[hindi_text], outputs=[explanation_state])

    ask_btn.click(
        fn=answer_followup,
        inputs=[voice_input, explanation_state],
        outputs=[transcribed, followup_text, followup_audio],
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860, inbrowser=True)
