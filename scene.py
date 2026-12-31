from functools import lru_cache
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from layout import wrap, scroll

INK='#102034'
BLUE='#1149EA'
MINT='#C3FF52'
PAPER='#EFF4FC'

@lru_cache(None)
def font(size,bold=True):
    names = [Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'/('arialbd.ttf' if bold else 'arial.ttf'),
             '/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',
             'DejaVuSans'+('-Bold' if bold else '')+'.ttf']
    for path in names:
        try:
            return ImageFont.truetype(str(path),size)
        except OSError:
            pass
    raise RuntimeError('Install Arial or DejaVu Sans')

def ease(x):
    return 1-(1-min(1,max(0,x)))**3

def label(d,xy,string,size,width,color=INK,bold=True):
    while font(size,bold).getlength(string)>width:
        size -= 2
        if size<32:
            raise ValueError('Shorten: '+string)
    d.text(xy,string,font=font(size,bold),fill=color,anchor='lt')

def panel(d,x,y,w,h,r,c):
    d.rounded_rectangle((x,y,x+w,y+h),r,fill=c)

def bubble(m):
    f=font(47,False)
    lines=wrap(m['t'],f,620)
    if len(lines)>6:
        raise ValueError('Split message: '+m['t'])
    w=int(max(f.getlength(l) for l in lines))+72
    h=len(lines)*60+48
    im=Image.new('RGBA',(w,h))
    d=ImageDraw.Draw(im)
    panel(d,0,0,w-1,h-1,36,BLUE if m['me'] else 'white')
    for i,line in enumerate(lines):
        d.text((34,30+i*60),line,font=f,anchor='lt',fill='white' if m['me'] else INK)
    return im

def build_classic(s):
    cards=[(m,bubble(m)) for m in s['messages']]
    english = s.get('language') == 'en'
    base=Image.new('RGB',(1080,1920),PAPER)
    d=ImageDraw.Draw(base)
    d.ellipse((560,-510,1480,410),fill='#D4E1FF')
    panel(d,82,140,336,68,34,INK)
    label(d,(114,160),'01  /  CHAT' if english else '01  /  ДИАЛОГ',32,280,'white')
    panel(d,76,623,900,930,72,'#C8D6EF')
    panel(d,76,600,900,930,72,INK)
    d.ellipse((129,659,159,689),fill=MINT)
    label(d,(189,651),s['channel'],44,700,'white')
    d.line((130,737,916,737),'#324156',3)

    def frame(t):
        im=base.copy()
        d=ImageDraw.Draw(im)
        label(d,(78,266+int(45*(1-ease(t/.45)))),s['title'],106,890)
        label(d,(76,405),s['accent'],142,900,BLUE)
        window=Image.new('RGB',(814,710),INK)
        items=[(m,b,ease((t-m['at'])/.38)) for m,b in cards if t>=m['at']]
        y=-round(scroll([(b.height+24)*p for _,b,p in items],710))
        for m,b,p in items:
            x=814-b.width if m['me'] else 0
            x+=int((1-p)*(100 if m['me'] else -100))
            tile=b if p==1 else b.copy()
            if p<1:
                tile.putalpha(tile.getchannel('A').point(lambda v:int(v*p)))
            window.paste(tile,(x,y+int(38*(1-p))),tile)
            y+=b.height+24
        im.paste(window,(119,780))
        dt=t-s['finish']
        if dt>=0:
            off=int(1920*(1-ease(dt/.52)))
            panel(d,0,off,1080,2000,64,BLUE)
            panel(d,82,off+160,376,68,34,MINT)
            label(d,(112,off+180),'02  /  RESULT' if english else '02  /  РЕЗУЛЬТАТ',32,320)
            label(d,(80,off+320),s['summary'],94,905,'white')
            label(d,(80,off+450),s['result'],98,905,MINT)
            panel(d,80,off+695,882,552,65,'white')
            for i,line in enumerate(s['details']):
                p=ease((dt-.25-i*.14)/.35)
                y=off+782+i*155
                if p>0:
                    d.ellipse((136,y,202,y+66),fill=MINT)
                    d.line([(150,y+32),(164,y+46),(188,y+18)],INK,7)
                    label(d,(235+int(70*(1-p)),y+7),line,54,625)
            if dt>.95:
                y=1420+int(60*(1-ease((dt-.95)/.4)))
                panel(d,80,y,882,140,70,INK)
                label(d,(142,y+46),s['cta'],51,744,'white')
        d.line((88,1660,951,1660),'#ADBFDD',9)
        d.line((88,1660,88+int(863*t/s['duration']),1660),MINT if dt>=0 else BLUE,9)
        return im
    return frame



def build_single(s, asset_root=None):
    if s.get('layout')=='glass':
        from premium import build_glass
        return build_glass(s)
    if s.get('layout') in ('mesh', 'character', 'media'):
        from extra_scenes import build_extra
        return build_extra(s, asset_root)
    if s.get('layout') in ('phone','kinetic','flow'):
        from motion import build_motion
        return build_motion(s)
    if s.get('layout')=='classic' or s.get('style')=='classic':
        return build_classic(s)
    from visual import build_visual
    return build_visual(s)


def build(s, asset_root=None):
    if s.get('scenes'):
        from timeline import build_timeline
        frame=build_timeline(s,asset_root,build_single)
    else:frame=build_single(s,asset_root)
    if s.get('caption_enabled'):
        from captions import overlay
        return overlay(frame,s)
    return frame
