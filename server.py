import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import json

app = FastAPI()

BIBLE_DATA = {
    "KJV": {
        "John": {"3": {"16": "For God so loved the world, that he gave his only begotten Son, that whosoever believeth in him should not perish, but have everlasting life."}},
        "Genesis": {"1": {"1": "In the beginning God created the heaven and the earth."}},
        "Psalm": {"23": {"1": "The Lord is my shepherd; I shall not want."}}
    },
    "NIV": {
        "John": {"3": {"16": "For God so loved the world, that he gave his one and only Son, that whoever believes in him shall not perish but have eternal life."}},
        "Genesis": {"1": {"1": "In the beginning God created the heavens and the earth."}},
        "Psalm": {"23": {"1": "The Lord is my shepherd, I lack nothing."}}
    }
}

def get_scripture_verse(version, book, chapter, verse):
    try:
        formatted_book = book.strip().title()
        chap = str(chapter).strip()
        vrs = str(verse).strip()
        text = BIBLE_DATA[version][formatted_book][chap][vrs]
        return json.dumps({"status": "success", "reference": f"{formatted_book} {chap}:{vrs} ({version})", "text": text})
    except KeyError:
        return json.dumps({"status": "error", "message": "Verse not found in demo data."})

@app.get("/dashboard")
def get_dashboard():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Media Operator Dashboard</title>
        <style>
            :root { --bg-main: #0f172a; --bg-card: #000000; --accent: #0ea5e9; --danger: #ef4444; --text-main: #f8fafc; --text-muted: #94a3b8; --border: #334155; }
            * { margin: 0; padding: 0; box-sizing: border-box; font-family: sans-serif; }
            body { background-color: var(--bg-main); color: var(--text-main); padding: 1.5rem; height: 100vh; display: flex; flex-direction: column; gap: 1.5rem; }
            header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); padding-bottom: 1rem; }
            .workspace { display: grid; grid-template-columns: 350px 1fr; gap: 1.5rem; flex: 1; }
            .control-panel { background-color: var(--bg-card); border: 1px solid var(--border); border-radius: 8px; padding: 1.25rem; display: flex; flex-direction: column; gap: 1.25rem; }
            .form-group { display: flex; flex-direction: column; gap: 0.5rem; }
            label { font-size: 0.85rem; color: var(--text-muted); }
            /* Update this block to explicitly force a dark background and bright white text color */
select, input { 
    -webkit-appearance: none;            /* Disables WebKit native OS rendering styling */
    -moz-appearance: none;               /* Disables Firefox styling links */
    appearance: none;                    /* Disables default system browser styling rules */
    background-color: #1e293b !important; /* Forced Dark Slate Box */
    color: #ffffff !important;           /* Forced White Text */
    border: 1px solid var(--border); 
    border-radius: 6px; 
    padding: 0.75rem; 
    font-size: 1rem; 
    outline: none;
    width: 100%;                         /* Ensures clean uniform filling bounds */
}

/* Forces style injection explicitly down into the option items selection engine */
option {
    background-color: #1e293b !important;
    color: #ffffff !important;
}


            .input-row { display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; }
            .btn-project { background-color: var(--accent); color: white; border: none; border-radius: 6px; padding: 1rem; font-size: 1rem; font-weight: 600; cursor: pointer; margin-top: auto; }
            .btn-clear { background-color: var(--danger); color: white; border: none; border-radius: 6px; padding: 1rem; font-size: 1rem; font-weight: 600; cursor: pointer; margin-top: 0.5rem; }
            .monitor-box { flex: 1; background-color: #000000; border: 2px solid var(--border); border-radius: 8px; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: 3rem; text-align: center; }
            .preview-text { font-size: 1.75rem; line-height: 1.5; }
            .preview-ref { font-size: 1.25rem; color: var(--accent); margin-top: 1.5rem; font-family: serif; font-weight: bold; }
        </style>
    </head>
    <body>
        <header><h1>GCTU Sanctuary Projection Engine</h1></header>
        <div class="workspace">
            <div class="control-panel">
                <div class="form-group">
                    <label>Translation</label>
                    <select id="version"><option value="KJV" selected>KJV</option><option value="NIV">NIV</option></select>
                </div>
                <div class="form-group">
                    <label>Book Name</label>
                    <input type="text" id="book" placeholder="e.g., John" value="John">
                </div>
                <div class="input-row">
                    <div class="form-group"><label>Chapter</label><input type="number" id="chapter" placeholder="3" value="3"></div>
                    <div class="form-group"><label>Verse</label><input type="number" id="verse" placeholder="16" value="16"></div>
                </div>
                <button class="btn-project" onclick="triggerProject()">Project Slide</button>
                <button class="btn-clear" onclick="triggerClear()">Clear Screen</button>
            </div>
            <div style="display:flex; flex-direction:column; gap:1rem;">
                <h2>Live Display Monitor Preview</h2>
                <div class="monitor-box">
                    <div class="preview-text" id="p-text">"Waiting for projection..."</div>
                    <div class="preview-ref" id="p-ref">Ready</div>
                </div>
            </div>
        </div>
        <script>
            function triggerProject() {
                const version = document.getElementById('version').value;
                const book = document.getElementById('book').value;
                const chapter = document.getElementById('chapter').value;
                const verse = document.getElementById('verse').value;
                
                pywebview.api.lookup(version, book, chapter, verse).then(response => {
                    const data = JSON.parse(response);
                    if(data.status === "success") {
                        document.getElementById('p-text').innerText = '"' + data.text + '"';
                        document.getElementById('p-ref').innerText = data.reference;
                    } else {
                        alert(data.message);
                    }
                });
            }

            function triggerClear() {
                // Signal Python backend to wipe screens
                pywebview.api.clear_screen();
                document.getElementById('p-text').innerText = '"Waiting for projection..."';
                document.getElementById('p-ref').innerText = "Ready";
            }
        </script>
    </body>
    </html>
    """)

@app.get("/projector-screen")
def get_projector():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Live Output Window</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { background-color: #000000; color: #ffffff; height: 100vh; width: 100vw; overflow: hidden; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: 5vh 8vw; text-align: center; }
            .scripture-output { font-size: 4.2vw; font-family: 'Georgia', serif; line-height: 1.45; flex-grow: 1; display: flex; align-items: center; justify-content: center; }
            .scripture-citation { font-size: 2.5vw; font-family: sans-serif; font-weight: 700; color: #38bdf8; text-transform: uppercase; letter-spacing: 0.08em; padding-top: 2rem; }
        </style>
    </head>
    <body>
        <div class="scripture-output" id="outputField">GCTU Projection Engine</div>
        <div class="scripture-citation" id="citationField">Ready</div>
        <script>
            function displayTargetVerse(text, reference) {
                document.getElementById('outputField').innerText = text;
                document.getElementById('citationField').innerText = reference;
            }
            function clearDisplayCanvas() {
                document.getElementById('outputField').innerText = "";
                document.getElementById('citationField').innerText = "";
            }
        </script>
    </body>
    </html>
    """)

if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8085)
