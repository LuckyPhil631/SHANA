import os, subprocess, whisper, requests, threading, time, psutil
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
import brain

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Path configuration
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
    text_lower = user_text.lower()
    # File management
    if 'what' in text_lower and ('in my' in text_lower or 'in the' in text_lower):
        for folder in ['documents', 'downloads', 'desktop', 'pictures', 'music', 'videos']:
            if folder in text_lower:
                response = brain.list_folder(folder)
                break
        else:
            response = brain.ask(user_text, memory)
    elif 'create a folder' in text_lower or 'make a folder' in text_lower:
        words = user_text.lower().replace('create a folder called', '').replace('make a folder called', '').replace(chr(34), '').replace(chr(39), '').strip()
        name = words.split()[0] if words else 'New Folder'
        location = 'desktop'
        for folder in ['documents', 'downloads', 'desktop']:
            if folder in text_lower:
                location = folder
        response = brain.create_folder(name, location)
    elif 'delete folder' in text_lower or 'remove folder' in text_lower:
        words = user_text.lower().replace('delete folder called', '').replace('remove folder called', '').replace('delete folder', '').replace('remove folder', '').strip()
        name = words.split()[0] if words else ''
        if name:
            response = f'Are you sure you want to delete the folder called {name}? Say yes delete {name} to confirm.'
        else:
            response = 'What folder would you like me to delete?'
    elif text_lower.startswith('yes delete '):
        name = user_text.split('yes delete ', 1)[-1].strip()
        response = brain.delete_folder(name)
    elif 'open folder' in text_lower or 'open project' in text_lower:
        import pathlib
        words = user_text.lower().replace('open folder called', '').replace('open folder', '').replace('open project called', '').replace('open project', '').replace('"', '').replace("'", '').strip()
        path = str(pathlib.Path.home()) + '/Desktop/' + words
        response = brain.open_url(path, words)
    elif 'open documents' in text_lower:
        response = brain.open_folder('documents')
    elif 'open downloads' in text_lower:
        response = brain.open_folder('downloads')
    elif 'open desktop' in text_lower:
        response = brain.open_folder('desktop')
    elif 'open pictures' in text_lower:
        response = brain.open_folder('pictures')
    elif 'open music' in text_lower:
        response = brain.open_folder('music')
    elif 'open videos' in text_lower:
        response = brain.open_folder('videos')
    elif 'open youtube' in text_lower:
        response = brain.open_url('https://youtube.com', 'YouTube')
    elif 'open hugging' in text_lower:
        response = brain.open_url('https://huggingface.co', 'HuggingFace')
    elif 'open gmail' in text_lower:
        response = brain.open_url('https://mail.google.com', 'Gmail')
    elif 'open reddit' in text_lower:
        response = brain.open_url('https://reddit.com', 'Reddit')
    elif 'open github' in text_lower:
        response = brain.open_url('https://github.com', 'GitHub')
    elif text_lower.startswith('search'):
        query = ' '.join(user_text.split()[1:])
        response = brain.web_search(query)
    else:
        response = brain.ask(user_text, memory)
    conversation_log.append(f"SHANA: {response}")
    emit('status_update', {'status': 'SPEAKING'})
    emit('shana_response', {'text': response})
    brain.speak(response)
    emit('status_update', {'status': 'IDLE'})

@socketio.on('start_listening')
def handle_listen():
    emit('status_update', {'status': 'LISTENING'})
    subprocess.Popen(["pw-record", "--target", "alsa_input.usb-JieLi_Technology_USB_Audio_2023.06.20-00.analog-stereo", INPUT_WAV])

@socketio.on('stop_listening')
def handle_stop():
    subprocess.run(["pkill", "arecord"])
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
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
