import shlex, os, subprocess, requests

MEMORY_PATH = "/media/llmcentral/USB STICK/SHANA_MEMORY/memory.txt"

def load_memory():
    if os.path.exists(MEMORY_PATH):
        with open(MEMORY_PATH, "r") as f:
            return f.read().strip()
    return ""

def save_memory(summary):
    os.makedirs(os.path.dirname(MEMORY_PATH), exist_ok=True)
    with open(MEMORY_PATH, "w") as f:
        f.write(summary)

def summarise_session(conversation):
    prompt = f"Summarise this conversation in a few bullet points:\n\n{conversation}\n\nSummary:"
    try:
        r = requests.post("http://localhost:11434/api/generate", json={
            "model": "qwen2.5:7b-instruct",
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.0}
        }, timeout=60)
        return r.json().get("response", "").strip()
    except:
        return ""

def ask(prompt, memory=""):
    memory_block = f"Previous session memory:\n{memory}\n\n" if memory else ""
    try:
        r = requests.post("http://localhost:11434/api/generate", json={
            "model": "qwen2.5:7b-instruct",
            "prompt": f"System: You are SHANA, a helpful local assistant. Be concise.\n{memory_block}User: {prompt}\nAssistant:",
            "stream": False,
            "options": {"temperature": 0.0}
        }, timeout=60)
        return r.json().get("response", "").strip()
    except:
        return "Connection error."

def speak(text):
    print(f"SHANA: {text}")
    safe_text = shlex.quote(text.replace('"', "'"))
    cmd = f'echo {safe_text} | ./venv/bin/piper --model ./piper_models/en_GB-alba-medium.onnx --output-raw | ffmpeg -f s16le -ar 22050 -ac 1 -i pipe:0 -ac 2 -f wav out.wav -y -loglevel quiet'
    subprocess.run(cmd, shell=True)
    subprocess.run(["aplay", "out.wav", "-q"])

def web_search(query):
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        if not results:
            return "I could not find anything on that."
        snippets = "\n".join([f"- {r['title']}: {r['body']}" for r in results])
        prompt = f"Based on these search results, give a concise spoken answer to: '{query}'\n\nResults:\n{snippets}\n\nAnswer:"
        r = requests.post("http://localhost:11434/api/generate", json={
            "model": "qwen2.5:7b-instruct",
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.0}
        }, timeout=60)
        return r.json().get("response", "").strip()
    except Exception as e:
        return f"Search failed: {str(e)}"

def open_url(url, description):
    try:
        subprocess.Popen(["xdg-open", url])
        return f"Opening {description} for you now."
    except:
        return f"Sorry, I could not open {description}."

import pathlib

KNOWN_FOLDERS = {
    'documents': str(pathlib.Path.home()) + '/Documents',
    'downloads': str(pathlib.Path.home()) + '/Downloads',
    'desktop': str(pathlib.Path.home()) + '/Desktop',
    'pictures': str(pathlib.Path.home()) + '/Pictures',
    'music': str(pathlib.Path.home()) + '/Music',
    'videos': str(pathlib.Path.home()) + '/Videos',
}

def open_folder(name):
    path = KNOWN_FOLDERS.get(name.lower(), str(pathlib.Path.home()) + '/' + name)
    if os.path.exists(path):
        subprocess.Popen(["xdg-open", path])
        return f"Opening {name} folder for you now."
    return f"I could not find a folder called {name}."

def list_folder(name):
    path = KNOWN_FOLDERS.get(name.lower(), str(pathlib.Path.home()) + '/' + name)
    if not os.path.exists(path):
        return f"I could not find a folder called {name}."
    items = os.listdir(path)
    if not items:
        return f"The {name} folder is empty."
    folders = [i for i in items if os.path.isdir(os.path.join(path, i))]
    files = [i for i in items if os.path.isfile(os.path.join(path, i))]
    result = f"In your {name} folder I can see "
    if folders:
        result += f"{len(folders)} folders: {', '.join(folders[:5])}. "
    if files:
        result += f"{len(files)} files: {', '.join(files[:5])}."
    return result

def create_folder(name, location='desktop'):
    base = KNOWN_FOLDERS.get(location.lower(), str(pathlib.Path.home()) + '/Desktop')
    path = os.path.join(base, name)
    if os.path.exists(path):
        return f"A folder called {name} already exists there."
    os.makedirs(path)
    return f"Done! I created a folder called {name} on your {location}."

def delete_folder(name, location='desktop'):
    base = KNOWN_FOLDERS.get(location.lower(), str(pathlib.Path.home()) + '/Desktop')
    path = os.path.join(base, name)
    if not os.path.exists(path):
        return f"I could not find a folder called {name}."
    import shutil
    shutil.rmtree(path)
    return f"Done! I deleted the folder called {name}."
