"""Run inside the separate optional Piper venv."""
import json,sys,wave
from pathlib import Path
from piper_tts import PiperVoice

def main():
    model,manifest,folder=sys.argv[1:]
    voice=PiperVoice.load(model)
    for i,text in enumerate(json.loads(Path(manifest).read_text(encoding='utf-8'))):
        with wave.open(str(Path(folder)/f'{i}.wav'),'wb') as out:
            voice.synthesize_wav(text,out)
if __name__=='__main__':main()
