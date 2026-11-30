import json, sys, urllib.request
def tts(text, voice, out, emotion="happy", intensity=1.0, tempo=1.0, model="ssfm-v30"):
    prompt = {"emotion_type": "preset", "emotion_preset": emotion, "emotion_intensity": intensity} if model == "ssfm-v30" else {"emotion_preset": emotion, "emotion_intensity": intensity}
    body = {"voice_id": voice, "text": text, "model": model, "language": "kor", "prompt": prompt,
            "output": {"volume": 100, "audio_pitch": 0, "audio_tempo": tempo, "audio_format": "wav"}, "seed": 7}
    req = urllib.request.Request("https://api.typecast.ai/v1/text-to-speech", data=json.dumps(body).encode(),
          headers={"Content-Type": "application/json", "X-API-KEY": "proxy-injected"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r: open(out, "wb").write(r.read()); return True
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read()[:400].decode(errors="replace")); return False
if __name__ == "__main__":
    print(tts(sys.argv[1], sys.argv[2], sys.argv[3]))
