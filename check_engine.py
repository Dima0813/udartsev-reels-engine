"""Smoke test: render, decode both streams, check timing and visible change."""
import json
import platform
import subprocess
import sys
import time
from pathlib import Path
from array import array
import imageio_ffmpeg
from render import render

def verify(path, spec):
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-v','error','-xerror','-i',str(path)]
    meta = imageio_ffmpeg.read_frames(str(path))
    try:
        info = next(meta)
    finally:
        meta.close()
    if info['size'] != (1080,1920) or info['fps'] != 30:
        raise ValueError('Expected portrait 1080x1920, 30 fps')
    frames = subprocess.check_output(cmd+['-map','0:v:0','-vf','scale=54:96','-pix_fmt','gray','-f','rawvideo','-'])
    unit = 54*96
    count = round(spec['duration']*30)
    if len(frames)!=count*unit or frames[:unit]==frames[-unit:]:
        raise ValueError('Wrong frame count or unchanged opening and end')
    audio = array('h',subprocess.check_output(cmd+['-map','0:a:0','-ac','1','-ar','48000','-f','s16le','-']))
    if sys.byteorder!='little':
        audio.byteswap()
    if abs(len(audio)-count*1600)>1600:
        raise ValueError('Audio length mismatch')
    for t in [m['at'] for m in spec['messages']]+[spec['finish']]:
        i=round(t*48000)
        if max(map(abs,audio[i:i+4800]),default=0)<500:
            raise ValueError(f'Missing notification at {t}s')
    print(f'{count} frames, 1080x1920, 30 fps; audio cues verified')

if __name__=='__main__':
    print(platform.system(),platform.release(),platform.machine(),sys.version.split()[0])
    source=Path('demo.json')
    target=Path('check-demo.mp4')
    start=time.monotonic()
    render(source,target)
    verify(target,json.loads(source.read_text(encoding='utf-8-sig')))
    print(f'PASS | Reels Engine 0.5.0 | {time.monotonic()-start:.1f} seconds')

