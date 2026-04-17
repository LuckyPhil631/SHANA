import os, subprocess, whisper, requests, threading, time, psutil
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
import brain

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# ============================================================
# USER CONFIGURATION — edit these to match your system
# Run: pactl list sources short   to find your mic device name
MIC_DEVICE = "alsa_input.usb-JieLi_Technology_USB_Audio_2023.06.20-00.analog-stereo"
# ============================================================

INPUT_WAV = "input.wav"
conversation_log = []
memory = brain.load_memory()

print("SHANA: Loading Whisper...")
model = whisper.load_model("medium", device="cpu")

if memory:
    print(f"SHANA: Memory loaded from USB.")
else:
    print(f"SHANA: No previous memory found.")

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('user_message')
def handle_message(data):
    user_text = data.get('text', '').strip()
    if not user_text: return
    conversation_log.append(f"User: {user_text}")
    emit('status_update', {'status': 'THINKING'})
    response = brain.ask(user_text, memory)
    conversation_log.append(f"SHANA: {response}")
    emit('status_update', {'status': 'SPEAKING'})
    emit('shana_response', {'text': response})
    brain.speak(response)
    emit('status_update', {'status': 'IDLE'})

@socketio.on('start_listening')
def handle_listen():
    emit('status_update', {'status': 'LISTENING'})
    subprocess.Popen(["pw-record", "--target", MIC_DEVICE, INPUT_WAV])

@socketio.on('stop_listening')
def handle_stop():
    subprocess.run(["pkill", "pw-record"])
    emit('status_update', {'status': 'THINKING'})
    if os.path.exists(INPUT_WAV):
        result = model.transcribe(INPUT_WAV, fp16=False)
        text = result["text"].strip()
        if text:
            emit('user_voice_text', {'text': text})
            handle_message({'text': text})
    emit('status_update', {'status': 'IDLE'})

@socketio.on('end_session')
def handle_end_session():
    if conversation_log:
        full_conversation = "\n".join(conversation_log)
        summary = brain.summarise_session(full_conversation)
        if summary:
            brain.save_memory(summary)
            print(f"SHANA: Session summary saved to USB.")
            emit('shana_response', {'text': 'Session saved. I will remember this next time.'})
        else:
            print(f"SHANA: Could not summarise session.")

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allo
