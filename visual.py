"""CPU-friendly visual themes; static gradients and shadows are cached per reel."""
from functools import lru_cache
import math
from PIL import Image, ImageDraw, ImageFilter, ImageColor
from layout import wrap
from scene import font, ease, label

SIZE = (1080, 1920)
THEMES = {
    'tech': dict(bg='#f2fbff', far='#c3e6fd', glow='#9ffbea', ink='#102239', sub='#436379', accent='#0754e8', highlight='#b8ff5a', card='#142c47', edge='#4e749a', window='#183452', incoming='#ffffff', reply='#1855e9', msg='#12273a', soft='#dcecfc', shadow='#154b7a', final='#ffffff', progress='#acc8df'),
    'neon': dict(bg='#0b102b', far='#21134d', glow='#194f78', ink='#f2f7ff', sub='#abc4eb', accent='#55f1e2', highlight='#d5fe60', card='#101b37', edge='#486387', window='#192345', incoming='#e9edff', reply='#584ad9', msg='#182246', soft='#252e58', shadow='#010318', final='#172449', progress='#3c507c'),
    'studio': dict(bg='#fffcf1', far='#f7d8b8', glow='#ffe485', ink='#35241e', sub='#806253', accent='#b73d24', highlight='#ffe06e', card='#382b25', edge='#98644c', window='#4a352c', incoming='#fff8e9', reply='#a63823', msg='#35241e', soft='#f2dfcc', shadow='#875b38', final='#fff9ec', progress='#d2b69a'),
}


def rgb(c):
    return ImageColor.getrgb(c)


def mix(a,b,x):
    return tuple(round(i+(j-i)*x) for i,j in zip(rgb(a) if isinstance(a,str) else a,rgb(b) if isinstance(b,str) else b))


def rr(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box,radius=radius,fill=fill,outline=outline,width=width)


def texttile(text, size, width, color, h, bold=True):
    im=Image.new('RGBA',(width,h)); label(ImageDraw.Draw(im),(0,0),text,size,width,color,bold)
    return im


def place(im, tile, x, y, p=1):
    if p<=0: return
    if p<1:
        tile=tile.copy(); tile.putalpha(tile.getchannel('A').point(lambda a: round(a*p)))
    im.paste(tile,(round(x),round(y)),tile)


@lru_cache(maxsize=3)
def backdrop(style):
    c=THEMES[style]
    small=Image.new('RGB',(135,240)); pixels=[]
    for y in range(240):
        for x in range(135):
            v=math.exp(-((x-112)**2/3400+(y-55)**2/4200))*.88
            w=math.exp(-((x-13)**2/2450+(y-163)**2/5600))*.8
            pixels.append(mix(mix(c['bg'],c['far'],v),c['glow'],w))
    small.putdata(pixels)
    im=small.resize(SIZE,Image.Resampling.BICUBIC)
    d=ImageDraw.Draw(im)
    # Sparse, softly coloured orbit outlines and dot matrix in the right margin.
    line=mix(c['bg'],c['far'],.65)
    for extend in (0,95,190):
        d.ellipse((715-extend,-295-extend,1400+extend,440+extend),outline=line,width=2)
    dot=mix(c['sub'],c['bg'],.75)
    for y in range(1520,1830,42):
        for x in range(795,1000,42):
            d.ellipse((x,y,x+4,y+4),fill=dot)
    return im


def shadow(im, box, radius, color, offset=22, blur=25, opacity=.32):
    mask=Image.new('L',im.size)
    x0,y0,x1,y1=box
    ImageDraw.Draw(mask).rounded_rectangle((x0,y0+offset,x1,y1+offset),radius,fill=round(255*opacity))
    im.paste(color,(0,0,im.width,im.height),mask.filter(ImageFilter.GaussianBlur(blur)))


def topbar(im, c, english, final=False):
    d=ImageDraw.Draw(im)
    rr(d,(84,132,510,199),34,c['card'])
    d.ellipse((108,155,128,175),fill=c['highlight'])
    label(d,(147,152),('02 / RESULT' if final else '01 / CHAT') if english else ('02 / РЕЗУЛЬТАТ' if final else '01 / ДИАЛОГ'),32,340,'white')
    d.text((990,152),'02 / 02' if final else '01 / 02',font=font(32),fill=c['sub'],anchor='rt')


def message_tile(c,m):
    f=font(43,False); lines=wrap(m['t'],f,632)
    if len(lines)>6: raise ValueError('Split message: '+m['t'])
    w=max(172,math.ceil(max(f.getlength(l) for l in lines))+72)
    h=len(lines)*55+56
    im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im)
    fill=c['reply'] if m['me'] else c['incoming']; fg='white' if m['me'] else c['msg']
    rr(d,(0,0,w-1,h-1),34,fill)
    if m['me']:
        # Two understated delivery ticks in the lower-right corner.
        for x in (w-45,w-33): d.line((x,h-17,x+5,h-12,x+16,h-25),mix('white',fill,.30),3,joint='curve')
    for i,line in enumerate(lines): d.text((34,24+i*55),line,font=f,anchor='lt',fill=fg)
    return im


def check_card(c, value, w=876,h=156):
    im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im)
    rr(d,(0,0,w-1,h-1),36,c['final'],c['progress'],2)
    rr(d,(23,27,125,129),30,c['highlight'])
    d.line([(52,77),(72,96),(100,59)],'#11273b',10,joint='curve')
    label(d,(157,51),value,54,w-193,c['ink'])
    return im


def build_visual(s):
    style=s.get('style','tech'); c=THEMES[style]; english=s.get('language')=='en'
    cards=[(m,message_tile(c,m)) for m in s['messages']]
    base=backdrop(style).copy(); topbar(base,c,english)
    title=texttile(s['title'],98,912,c['ink'],120)
    accent=texttile(s['accent'],137,912,c['accent'],160)
    # Floating chat appliance, with a blurred shadow and a gradient shell.
    outer=(76,560,1004,1530)
    shadow(base,outer,76,c['shadow'],26,35,.30 if style!='neon' else .65)
    d=ImageDraw.Draw(base)
    rr(d,outer,76,c['card'],c['edge'],3)
    rr(d,(91,575,989,1515),64,c['window'],c['edge'],2)
    rr(d,(106,595,974,758),51,c['card'])
    rr(d,(132,625,224,717),28,c['highlight'])
    rr(d,(151,647,207,687),12,c['card'])
    d.polygon([(163,681),(163,699),(180,683)],fill=c['card'])
    for x in (166,179,192): d.ellipse((x,662,x+5,667),fill=c['highlight'])
    label(d,(254,627),s['channel'],44,674,'white')
    d.ellipse((257,695,271,709),fill=c['highlight'])
    label(d,(284,689),'MESSAGES' if english else 'ПЕРЕПИСКА',32,610,'#b9d1e8',False)
    d.line((130,763,950,763),c['edge'],2)
    # Separate compositing window, so scrolling never escapes the phone.
    win_x,win_y,win_w,win_h=124,787,832,682
    window=Image.new('RGB',(win_w,win_h),c['window'])
    d=ImageDraw.Draw(base)
    rr(d,(414,1484,666,1494),5,c['edge'])
    final=backdrop(style).copy();topbar(final,c,english,True)
    final_title=texttile(s['summary'],89,912,c['ink'],115)
    final_result=texttile(s['result'],106,912,c['accent'],130)
    details=[check_card(c,x) for x in s['details']]
    # Result panel: an outlined status card with a vivid check, separate tiles and CTA.
    end_shadow=(82,578,998,1444)
    shadow(final,end_shadow,68,c['shadow'],23,30,.20 if style!='neon' else .45)
    d=ImageDraw.Draw(final)
    rr(d,end_shadow,68,c['card'],c['edge'],2)
    rr(d,(112,610,968,758),42,c['window'])
    rr(d,(139,632,237,730),28,c['highlight'])
    d.line([(161,682),(180,702),(215,660)],'#11273b',10,joint='curve')
    label(d,(265,652),'READY TO HAND OFF' if english else 'ПОДГОТОВЛЕНО',40,654,'white')
    label(d,(265,707),('DETAILS' if english else 'ДЕТАЛИ'),32,640,'#bfd4ed',False)
    cta=Image.new('RGBA',(916,138)); q=ImageDraw.Draw(cta)
    rr(q,(0,0,915,137),40,c['accent']); cta_fg='#0b1730' if style=='neon' else 'white'
    label(q,(44,43),s['cta'],46,780,cta_fg)
    q.line((836,68,874,68),cta_fg,6);q.line((857,51,874,68,857,85),cta_fg,6,joint='curve')

    def progress(im,t,dt):
        d=ImageDraw.Draw(im)
        rr(d,(84,1725,996,1735),5,c['progress'])
        fill=int(912*min(1,max(0,t/s['duration'])))
        if fill: rr(d,(84,1725,84+fill,1735),5,c['accent'])
        label(d,(84,1768),('CONVERSATION' if english else 'ДИАЛОГ') if dt<0 else ('RESULT' if english else 'РЕЗУЛЬТАТ'),32,480,c['sub'],False)
        d.text((996,1768),f'{min(100,round(100*t/s["duration"])):02d}%',font=font(32),fill=c['sub'],anchor='rt')

    def chat(t):
        im=base.copy()
        p=ease((t+.20)/.48); a=ease((t+.18)/.60)
        place(im,title,84,255+38*(1-p),p);place(im,accent,82,378+54*(1-a),a)
        w=window.copy()
        # Animate the layout height and opacity together for smooth scrolling.
        items=[(m,b,ease((t-m['at'])/.42)) for m,b in cards if t>=m['at']]
        total=sum((b.height+20)*p for _,b,p in items)
        y=round(-max(0,total-win_h-20))
        for m,b,p in items:
            x=(win_w-b.width if m['me'] else 0)+(1-p)*(70 if m['me'] else -70)
            place(w,b,x,y+30*(1-p),p);y+=(b.height+20)*p
        # Typing indicator just before a new message, with true message timing.
        next_message=next((m for m,_ in cards if m['at']>t),None)
        if next_message and .10<next_message['at']-t<.65 and y+56<win_h:
            x=win_w-116 if next_message['me'] else 0
            q=ImageDraw.Draw(w);rr(q,(x,y,x+112,y+43),22,c['edge'])
            for i in range(3):
                k=.55+.45*math.sin(13*t-i*1.1); r=round(5+3*k)
                q.ellipse((x+27+i*28-r,y+21-r,x+27+i*28+r,y+21+r),fill='#dce8f8')
        im.paste(w,(win_x,win_y));return im

    def end(t,dt):
        im=final.copy();p=ease(dt/.42)
        place(im,final_title,84,266+34*(1-p),p);place(im,final_result,84,392+44*(1-p),p)
        for i,tile in enumerate(details):
            a=ease((dt-.22-i*.17)/.42);place(im,tile,102+65*(1-a),798+i*190+25*(1-a),a)
        a=ease((dt-.90)/.38);place(im,cta,82,1510+32*(1-a),a)
        return im

    def frame(t):
        dt=t-s['finish']
        if dt<0: im=chat(t)
        else:
            im=end(t,dt)
            if dt<.38:
                p=ease(dt/.38); im=Image.blend(chat(t),im,p)
        progress(im,t,dt); return im
    # Validate text widths before encoding (even if a specific time isn't previewed).
    return frame
