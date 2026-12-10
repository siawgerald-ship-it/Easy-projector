import webview
import sys
import json
from server import get_scripture_verse

class ApiBridge:
    def __init__(self):
        self.dashboard_window = None
        self.projector_window = None

    def lookup(self, version, book, chapter, verse):
        res_json = get_scripture_verse(version, book, chapter, verse)
        data = json.loads(res_json)
        
        if data["status"] == "success" and self.projector_window:
            js_code = f"displayTargetVerse(`{data['text']}`, `{data['reference']}`);"
            self.projector_window.evaluate_js(js_code)
            
        return res_json

    def clear_screen(self):
        if self.projector_window:
            # Inject the clear function directly into the projector window DOM
            self.projector_window.evaluate_js("clearDisplayCanvas();")
        return "cleared"

if __name__ == "__main__":
    bridge = ApiBridge()
    
    bridge.dashboard_window = webview.create_window(
        "Operator Panel", "http://localhost:8085/dashboard", 
        width=1200, height=700, js_api=bridge
    )
    bridge.projector_window = webview.create_window(
        "Projector Output", "http://localhost:8085/projector-screen", 
        width=800, height=600, x=100, y=100
    )
    
    webview.start()
    sys.exit(0)
