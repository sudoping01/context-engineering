"""python tts.py ENV_FILE [ids...]  ->  voice/<id>.wav, one per scene. Existing files are kept unless named."""
import json,base64,urllib.request,urllib.error,os,sys,time,wave
from concurrent.futures import ThreadPoolExecutor
from script import SAY,VOICE
MODEL=os.environ.get("TTS_MODEL","gemini-3.8-flash-tts")
K=[l.split("=",1)[1].strip().strip("\"'") for l in open(sys.argv[1]) if l.startswith("GEMINI_API_KEY")][0]; only=sys.argv[2:]; os.makedirs("voice",exist_ok=True)
def one(s):
    f=f"voice/{s[0]}.wav"
    if (only and s[0] not in only) or (not only and os.path.exists(f)): return s[0],"kept"
    b=json.dumps({"contents":[{"parts":[{"text":s[2]}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":VOICE}}}}}).encode(); m="failed"
    for n in range(5):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",b,{"x-goog-api-key":K,"Content-Type":"application/json"}),timeout=90)); a=base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            if a[:4]==b"RIFF": open(f,"wb").write(a)
            else:
                w=wave.open(f,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(a); w.close()
            return s[0],"ok"
        except urllib.error.HTTPError as e: m=f"HTTP {e.code} "+e.read().decode()[:160].replace(K,"***"); time.sleep(6*(n+1))
        except Exception as e: m=type(e).__name__; time.sleep(4)
    return s[0],m
with ThreadPoolExecutor(4) as x:
    for r in x.map(one,SAY): print(*r)
