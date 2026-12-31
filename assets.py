"""Local, normalized user media. Assets have opaque IDs, never user paths."""
import json, re, shutil, subprocess, tempfile, uuid, wave
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageOps
import imageio_ffmpeg

ID = re.compile(r'^[0-9a-f]{32}$')
MAX_UPLOAD = 80 * 1024 * 1024
VIDEO_FPS = 15
VIDEO_LIMIT = 15


def asset_info(root, ident):
    if not isinstance(ident,str) or not ID.fullmatch(ident):
        raise ValueError('Invalid media ID')
    p=Path(root)/ident
    try: meta=json.loads((p/'meta.json').read_text(encoding='utf-8'))
    except (OSError,ValueError): raise ValueError('Media is missing from this project; import it again.') from None
    if meta.get('id')!=ident or meta.get('kind') not in ('image','video','audio'):raise ValueError('Invalid media metadata')
    return p,meta


def list_assets(root):
    out=[]
    for p in Path(root).glob('*'):
        if p.is_dir() and ID.fullmatch(p.name):
            try: out.append(asset_info(root,p.name)[1])
            except ValueError: pass
    return sorted(out,key=lambda a:a.get('name','').lower())


def run_ffmpeg(args, timeout=120):
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-nostdin','-v','error','-y','-threads','2','-filter_threads','1']+args
    try: subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=timeout)
    except (subprocess.CalledProcessError,subprocess.TimeoutExpired):raise ValueError('Could not decode the selected media. Use a standard JPG, PNG, MP4, WAV or MP3.') from None


def import_asset(root, source, kind, name):
    if kind not in ('image','video','audio'):raise ValueError('Unknown media kind')
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    ident=uuid.uuid4().hex;target=root/ident;target.mkdir()
    meta={'id':ident,'kind':kind,'name':str(name)[:160]}
    try:
        if kind=='image':
            with Image.open(source) as im:
                if im.width*im.height>40_000_000:raise ValueError('Image exceeds 40 megapixels')
                im=ImageOps.exif_transpose(im).convert('RGB');im.thumbnail((1920,1920),Image.Resampling.LANCZOS);im.save(target/'photo.jpg',quality=92)
        elif kind=='video':
            run_ffmpeg(['-protocol_whitelist','file,pipe','-i',str(source),'-map','0:v:0','-an','-t',str(VIDEO_LIMIT),'-vf','scale=1080:1080:force_original_aspect_ratio=decrease:force_divisible_by=2,fps=15','-q:v','3','-start_number','0',str(target/'frame%04d.jpg')])
            count=len(list(target.glob('frame*.jpg')))
            if not count:raise ValueError('No video frames')
            meta.update(frames=count,duration=count/VIDEO_FPS)
        else:
            run_ffmpeg(['-protocol_whitelist','file,pipe','-i',str(source),'-map','0:a:0','-vn','-t','90','-ar','48000','-ac','1','-c:a','pcm_s16le',str(target/'voice.wav')])
            with wave.open(str(target/'voice.wav'),'rb') as w:duration=w.getnframes()/w.getframerate()
            if not duration:raise ValueError('No audio')
            meta['duration']=duration
        (target/'meta.json').write_text(json.dumps(meta,ensure_ascii=False),encoding='utf-8')
        return meta
    except Exception:
        shutil.rmtree(target,ignore_errors=True)
        raise


def media_frame(root,ident,local_time,width,height):
    path,meta=asset_info(root,ident)
    if meta['kind']=='image': fname=path/'photo.jpg'
    elif meta['kind']=='video':
        idx=int(max(0,local_time)*VIDEO_FPS)%meta['frames'];fname=path/f'frame{idx:04}.jpg'
    else: raise ValueError('Select a photo or video for a media scene')
    return fitted_frame(str(fname),width,height).copy()


@lru_cache(maxsize=12)
def fitted_frame(fname,width,height):
    with Image.open(fname) as im:return ImageOps.fit(im.convert('RGB'),(width,height),Image.Resampling.LANCZOS)
