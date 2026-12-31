"""Render an offline chat reel with synthetic UI pops."""
import argparse, json, math, subprocess, tempfile, wave, struct
from pathlib import Path
import imageio_ffmpeg
from scene import build
from layout import check
from assets import asset_info

def sound(s,path,frames):
    rate=48000
    data=bytearray(frames*1600*2)
    events=[(m['at'],630 if m['me'] else 460) for m in s['messages']]
    for at,f in events+[(s['finish'],810)]:
        for i in range(9600):
            t=i/rate
            tone=math.sin(math.tau*f*(t-1.6*t*t))
            v=int(10500*tone*min(1,i/140)*math.exp(-32*t))
            struct.pack_into('<h',data,2*(round(at*rate)+i),v)
    with wave.open(str(path),'wb') as out:
        out.setparams((1,2,rate,0,'NONE',''))
        out.writeframes(data)

def render(source,target,asset_root=None):
    s=json.loads(source.read_text(encoding='utf-8-sig'))
    check(s)
    if target.suffix.lower()!='.mp4':
        raise ValueError('Output must be MP4')
    asset_root=asset_root or source.parent/'assets'
    frame=build(s,asset_root)
    count=round(s['duration']*30)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        track=Path(tmp)/'fx.wav'
        video=Path(tmp)/'out.mp4'
        sound(s,track,count)
        voice=s.get('voice',[])
        # Mix speech into the exact event timeline, then normalize to a safe PCM peak.
        if voice:
            import array
            samples=array.array('h',[0])*(count*1600)
            with wave.open(str(track),'rb') as f: samples=array.array('h',f.readframes(count*1600))
            speech=array.array('i',[0])*(count*1600)
            for seg in voice:
                path,meta=asset_info(asset_root,seg['asset'])
                if meta['kind']!='audio':raise ValueError('Voice clip must be an audio asset')
                with wave.open(str(path/'voice.wav'),'rb') as f:
                    if (f.getframerate(),f.getnchannels(),f.getsampwidth())!=(48000,1,2):raise ValueError('Invalid voice format')
                    data=array.array('h',f.readframes(f.getnframes()))
                offset=round(seg['at']*48000)
                for i,v in enumerate(data[:max(0,len(speech)-offset)]):speech[offset+i]+=v
            peak=max(1,max(map(abs,speech)));factor=min(2.0,23500/peak)
            out=array.array('h',(max(-32767,min(32767,round(v*factor+fx*.20))) for v,fx in zip(speech,samples)))
            with wave.open(str(track),'wb') as f:f.setparams((1,2,48000,0,'NONE',''));f.writeframes(out.tobytes())
        cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-f','rawvideo',
             '-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','pipe:0','-i',str(track),
             '-c:v','libx264','-threads','3','-preset','veryfast','-crf','18',
             '-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(video)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            try:
                for i in range(count):
                    proc.stdin.write(frame(i/30).tobytes())
            finally:
                proc.stdin.close()
            if proc.wait():
                raise RuntimeError('FFmpeg failed')
        video.replace(target)
    print(target.resolve())

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('source',type=Path)
    args.add_argument('target',type=Path)
    p=args.parse_args()
    render(p.source,p.target)

