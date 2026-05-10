import tkinter as tk
from tkinter import messagebox, font
import threading
import os

# --- 1. LOAD THE BULLY.TXT FILE ---
def load_local_words():
    """Loads words from bully.txt into a set for fast lookup."""
    file_path = 'bully.txt'
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                # We use a set for faster searching performance
                return {line.strip().lower() for line in f.readlines() if line.strip()}
        except Exception as e:
            print(f"Error reading file: {e}")
            return {"idiot", "loser", "stupid"} # minimal fallback
    else:
        print("bully.txt not found. Using internal fallback.")
        return {"idiot", "loser", "stupid"}

# Initialize the local list
LOCAL_BULLY_WORDS = load_local_words()

# --- 2. AI INITIALIZATION (BACKGROUND) ---
AI_READY = False
classifier = None

def load_ai():
    global AI_READY, classifier
    try:
        from transformers import pipeline
        # Lightweight model that is faster to load
        classifier = pipeline("text-classification", model="distilbert-base-uncased-finetuned-sst-2-english")
        AI_READY = True
        print("AI Model loaded and ready.")
    except Exception as e:
        print(f"AI could not be loaded: {e}")

# Start AI loading thread so the GUI opens immediately
threading.Thread(target=load_ai, daemon=True).start()

# --- 3. DETECTION LOGIC ---
def run_scan():
    text = input_text.get("1.0", "end-1c").strip()
    
    if not text:
        messagebox.showwarning("Input Error", "Please enter text to scan.")
        return

    text_lower = text.lower()
    
    # PHASE A: FAST SCAN (Uses your bully.txt)
    found_words = [word for word in LOCAL_BULLY_WORDS if word in text_lower]
    
    if found_words:
        # If we find a word from your list, we stop here and flag it
        update_ui(f"🚨 Detected: Keyword '{found_words[0]}' detected", "#e74c3c")
        return

    # PHASE B: AI DEEP SCAN (Context analysis)
    if AI_READY and classifier:
        update_ui("🧠 AI is analyzing context...", "#3498db")
        threading.Thread(target=process_ai, args=(text,), daemon=True).start()
    else:
        update_ui("✅ No keywords found. (AI still loading...)", "#27ae60")

def process_ai(text):
    result = classifier(text)[0]
    # Check if the AI finds the sentiment 'NEGATIVE' with high confidence
    if result['label'] == 'NEGATIVE' and result['score'] > 0.85:
        msg = f"⚠️ AI Deep Scan: Hostile ({round(result['score']*100)}%)"
        color = "#e74c3c"
    else:
        msg = "✅ AI Analysis: Message appears safe"
        color = "#2ecc71"
    
    root.after(0, lambda: update_ui(msg, color))

def update_ui(text, color):
    result_label.config(text=text, fg=color)
    status_frame.config(highlightbackground=color)

# --- 4. GUI DESIGN ---
root = tk.Tk()
root.title("CyberSync (Keywords + AI)")
root.geometry("500x550")
root.configure(bg="#f5f6fa")

header = tk.Label(root, text="🛡️ CyberSync", font=("Helvetica", 16, "bold"), 
                 bg="#2f3640", fg="white", pady=20)
header.pack(fill="x")

main_frame = tk.Frame(root, bg="#f5f6fa", padx=30, pady=20)
main_frame.pack(expand=True, fill="both")

tk.Label(main_frame, text="Enter message:", bg="#f5f6fa", font=("Helvetica", 10)).pack(anchor="w")

input_text = tk.Text(main_frame, height=8, width=40, font=("Segoe UI", 11),
                    relief="flat", highlightthickness=1, highlightbackground="#dcdde1",
                    padx=10, pady=10)
input_text.pack(fill="x", pady=(5, 15))

scan_btn = tk.Button(main_frame, text="Run Hybrid Scan", command=run_scan,
                    bg="#4834d4", fg="white", font=("Helvetica", 11, "bold"),
                    relief="flat", pady=12, cursor="hand2")
scan_btn.pack(fill="x")

status_frame = tk.Frame(main_frame, bg="white", highlightthickness=2, highlightbackground="#dcdde1", pady=20)
status_frame.pack(fill="x", pady=25)

result_label = tk.Label(status_frame, text="Waiting for input...", font=("Helvetica", 11, "bold"),
                       bg="white", fg="#7f8c8d")
result_label.pack()

root.mainloop()