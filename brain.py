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
