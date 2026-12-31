"""Render an offline chat reel with synthetic UI pops."""
import argparse, json, math, subprocess, tempfile, wave, struct
from pathlib import Path
import imageio_ffmpeg
from scene import build
from layout import check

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

def render(source,target):
    s=json.loads(source.read_text(encoding='utf-8-sig'))
    check(s)
    if target.suffix.lower()!='.mp4':
        raise ValueError('Output must be MP4')
    frame=build(s)
    count=round(s['duration']*30)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        track=Path(tmp)/'fx.wav'
        video=Path(tmp)/'out.mp4'
        sound(s,track,count)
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

