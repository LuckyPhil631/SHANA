let isRecording = false;
const socket = io();

const messageInput = document.getElementById('messageInput');
const sendButton = document.getElementById('sendButton');
const micButton = document.getElementById('micButton');
const log = document.getElementById('conversationLog');

// Send typed message
sendButton.onclick = () => {
    const text = messageInput.value;
    if (text) {
        appendMessage('User', text);
        socket.emit('user_message', {text: text});
        messageInput.value = '';
    }
};

// Allow Enter key
messageInput.addEventListener("keypress", (event) => {
    if (event.key === "Enter") {
        sendButton.click();
    }
});

// Microphone button (Push to Talk)
micButton.onclick = () => {
    if (!isRecording) {
        isRecording = true;
        micButton.innerText = "⏹";
        micButton.style.background = "rgba(255, 0, 0, 0.6)";
        socket.emit('start_listening');
    } else {
        isRecording = false;
        micButton.innerText = "🎤";
        micButton.style.background = "";
        socket.emit('stop_listening');
    }
};

// Receive voice transcription
socket.on('user_voice_text', (data) => {
    appendMessage('User (Voice)', data.text);
});

// Receive response
socket.on('shana_response', (data) => {
    appendMessage('SHANA', data.text);
});

// Update status
socket.on('status_update', (data) => {
    document.getElementById('statusTitle').innerText = data.status;
    const orb = document.getElementById('statusOrb');
    
    if (data.status === 'LISTENING') {
        orb.style.boxShadow = "0 0 50px #ff0000";
    } else if (data.status === 'THINKING') {
        orb.style.boxShadow = "0 0 50px #ff00d4";
    } else if (data.status === 'SPEAKING') {
        orb.style.boxShadow = "0 0 50px #00ff88";
    } else {
        orb.style.boxShadow = "0 0 30px #00d4ff";
    }
});

// Update hardware stats
socket.on('sys_stats', (data) => {
    document.getElementById('cpuUsage').innerText = data.cpu;
    document.getElementById('cpuBar').style.width = data.cpu_val + "%";
    document.getElementById('vramUsage').innerText = data.vram;
    document.getElementById('vramBar').style.width = data.vram_val + "%";
});

function appendMessage(sender, text) {
    const div = document.createElement('div');
    div.style.marginBottom = "15px";
    div.innerHTML = `<strong style="color: #00d4ff;">${sender}:</strong> <span style="color: #e0f7fa;">${text}</span>`;
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
}

// End Session button
document.getElementById('endSessionButton').addEventListener('click', () => {
    socket.emit('end_session');
    appendMessage('SYSTEM', 'Saving session memory to USB...');
});
