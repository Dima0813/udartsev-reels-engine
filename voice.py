"""Optional offline Windows SAPI voice and deterministic speech-based retiming."""
import base64, json, math, os, subprocess, tempfile
from pathlib import Path
from bisect import bisect_right
from assets import import_asset
from layout import check
from captions import narration, cues


def retime(spec,clips):
    """One measured clip per message plus final narration. Re-map scene start times."""
    if len(clips)!=len(spec['messages'])+1:raise ValueError('Missing voice segment')
    result=json.loads(json.dumps(spec));old=[0]+[m['at'] for m in spec['messages']]+[spec['finish'],spec['duration']]
    new=[0];t=.4;voices=[]
    for m,clip in zip(result['messages'],clips):
        m['at']=round(t,1);new.append(m['at']);voices.append({'asset':clip['id'],'at':m['at']});t=m['at']+max(1.0,math.ceil((clip['duration']+.35)*10)/10)
    result['finish']=round(max(t,result['messages'][-1]['at']+1),1);new.append(result['finish'])
    voices.append({'asset':clips[-1]['id'],'at':result['finish']});result['duration']=round(result['finish']+max(2.2,math.ceil((clips[-1]['duration']+.55)*10)/10),1);new.append(result['duration']);result['voice']=voices
    if result['duration']>90:raise ValueError('Voice exceeds the 90-second limit; shorten the script.')
    # Preserve the relative position of scene cuts between existing event anchors.
    for sc in result.get('scenes',[]):
        at=sc['at']
        if at==0:continue
        i=min(len(old)-2,max(0,bisect_right(old,at)-1));den=max(.0001,old[i+1]-old[i]);p=(at-old[i])/den
        sc['at']=round(new[i]+p*(new[i+1]-new[i]),1)
    prev=-1
    for sc in result.get('scenes',[]):
        if sc['at']<prev+.5:sc['at']=round(prev+.5,1)
        prev=sc['at']
    result['captions']=cues(result,clips)
    check(result);return result


def windows_voice(spec,root):
    if os.name!='nt':raise ValueError('System voice generation is available on Windows only. You can import WAV or MP3 here.')
    rows=narration(spec)
    lang='en' if spec.get('language')=='en' else 'ru'
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp);(p/'speech.json').write_text(json.dumps({'texts':rows,'lang':lang},ensure_ascii=False),encoding='utf-8-sig')
        script=Path(__file__).with_name('speech.ps1')
        try:
            env={**os.environ,'UDARTSEV_SPEECH_INPUT':str(p/'speech.json'),'UDARTSEV_SPEECH_OUTPUT':str(p)}
            encoded=base64.b64encode(script.read_text(encoding='utf-8').encode('utf-16le')).decode('ascii')
            r=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-EncodedCommand',encoded],env=env,capture_output=True,timeout=180)
        except (OSError,subprocess.TimeoutExpired):raise ValueError('Could not start the Windows voice engine') from None
        if r.returncode or not all((p/f'{i}.wav').exists() for i in range(len(rows))):
            raise ValueError('No matching installed Windows voice, or speech synthesis failed. Install a Russian speech voice in Windows Settings or import WAV/MP3.')
        clips=[import_asset(root,p/f'{i}.wav','audio',f'Voice {i+1}') for i in range(len(rows))]
        return retime(spec,clips)

def piper_voice(spec,root,engine_python=None,model=None):
    here=Path(__file__).resolve().parent
    engine_python=Path(engine_python or here/('.voicevenv/Scripts/python.exe' if os.name=='nt' else '.voicevenv/bin/python'))
    model=Path(model or here/'voices/ru_RU-dmitri-medium.onnx')
    if not engine_python.is_file() or not model.is_file() or not Path(str(model)+'.json').is_file():
        raise ValueError('Piper не установлен. Закрой редактор, запусти INSTALL_PIPER.cmd, затем открой редактор снова.')
    if spec.get('language','ru')!='ru':
        raise ValueError('Piper Dmitri supports Russian narration.')
    rows=narration(spec)
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp);manifest=p/'speech.json'
        manifest.write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
        try:
            r=subprocess.run([str(engine_python.absolute()),str(here/'piper_worker.py'),str(model.resolve()),str(manifest),str(p)],capture_output=True,timeout=300)
        except (OSError,subprocess.TimeoutExpired):
            raise ValueError('Piper did not complete speech synthesis.') from None
        if r.returncode or not all((p/f'{i}.wav').exists() for i in range(len(rows))):
            raise ValueError('Piper could not synthesize the voice. Check INSTALL_PIPER.cmd.')
        clips=[import_asset(root,p/f'{i}.wav','audio',f'Piper {i+1}') for i in range(len(rows))]
        return retime(spec,clips)
