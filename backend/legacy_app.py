import os
import tempfile
import numpy as np
import sounddevice as sd
import whisper
import requests
from gtts import gTTS
from playsound import playsound
import scipy.io.wavfile
import json


# ==============================
# STEP 1: Record voice
# ==============================
def record_audio(duration=5, samplerate=16000):
    print("\n🎙️ Speak now... (recording for", duration, "seconds)")
    audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype='float32')
    sd.wait()
    print("✅ Recording complete.\n")
    return np.squeeze(audio)


# ==============================
# STEP 2: Save to WAV file
# ==============================
def save_audio(audio, samplerate=16000, filename="input.wav"):
    scipy.io.wavfile.write(filename, samplerate, (audio * 32767).astype(np.int16))
    return filename


# ==============================
# STEP 3: Transcribe using Whisper
# ==============================
def transcribe_audio(filename):
    print("🧠 Transcribing speech to text...")
    model = whisper.load_model("base")
    result = model.transcribe(filename)
    text = result["text"].strip()

    if not text:
        print("❌ No speech detected. Please try speaking louder or closer to the mic.")
        return None

    print("🗣️ You said:", text)
    return text


# ==============================
# STEP 4: Query Ollama locally (stream-safe)
# ==============================
def query_ollama(prompt):
    print("\n🤖 Thinking...")
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "llama3", "prompt": prompt},
            stream=True,   # ✅ enables streaming output
            timeout=120
        )

        full_text = ""
        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line.decode("utf-8"))
                    if "response" in data:
                        full_text += data["response"]
                except json.JSONDecodeError:
                    continue

        full_text = full_text.strip()
        if not full_text:
            return "No response generated."

        return full_text

    except requests.exceptions.RequestException as e:
        return f"❌ Could not connect to Ollama. Is it running?\nError: {e}"


# ==============================
# STEP 5: Speak back the answer
# ==============================
def speak_text(text):
    if not text or not text.strip():
        print("⚠️ Could not play audio: No text to speak")
        return

    print("\n🔊 AI says:", text)
    try:
        temp_path = os.path.join(tempfile.gettempdir(), "reply_temp.mp3")
        tts = gTTS(text)
        tts.save(temp_path)

        print("🎧 Playing response...")
        playsound(temp_path)

        if os.path.exists(temp_path):
            os.remove(temp_path)
    except Exception as e:
        print(f"⚠️ Could not play audio: {e}")


# ==============================
# MAIN PROGRAM
# ==============================
if __name__ == "__main__":
    print("🤖 AI Wellness Coach is ready!\n")

    audio_data = record_audio(duration=5)
    filename = save_audio(audio_data)
    text = transcribe_audio(filename)

    if text:
        response = query_ollama(text)
        speak_text(response)
