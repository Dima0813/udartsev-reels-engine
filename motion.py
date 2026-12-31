"""Distinct motion layouts for the same script. Pillow only; no GPU or AI service."""
from bisect import bisect_right
from functools import lru_cache
import math
from PIL import Image, ImageDraw, ImageFilter
from layout import wrap
from scene import font, ease, label
from visual import THEMES, backdrop, mix, rr, place, shadow, texttile


# Shared typography: accept the full script text, shrink only as needed and wrap
# into a known region. Each tile is prepared once, rather than drawn every frame.
def fitted(value,width,height,size,bold=True,minimum=36,gap=.19):
    for n in range(size, minimum-1, -2):
        f=font(n,bold);lines=wrap(value,f,width-6);step=round(n*(1+gap))
        if len(lines)*step<=height: return f,lines,step
    raise ValueError('Shorten: '+value)


def block(value, width, height, size, color, bold=True, minimum=36, gap=.19):
    f,lines,step=fitted(value,width,height,size,bold,minimum,gap)
    im=Image.new('RGBA',(width,height));d=ImageDraw.Draw(im)
    for i,line in enumerate(lines): d.text((0,i*step),line,font=f,fill=color,anchor='lt')
    return im,len(lines)*step


def as_tile(value,w,h,size,color,bold=True,minimum=36):
    return block(value,w,h,size,color,bold,minimum)[0]


def status_icon(d,x,y,size,fill,fg,kind):
    rr(d,(x,y,x+size,y+size),round(size*.28),fill)
    u=size/100
    def pt(*p): return tuple(round((x if i%2==0 else y)+v*u) for i,v in enumerate(p))
    if kind=='chat':
        rr(d,pt(21,25,79,67),round(10*u),fg)
        d.polygon([pt(31,60),pt(31,78),pt(49,65)],fill=fg)
        for a in (35,50,65): d.ellipse(pt(a-3,43,a+3,49),fill=fill)
    elif kind=='check':
        d.line([pt(25,49),pt(43,68),pt(77,32)],fg,max(3,round(10*u)),joint='curve')
    else:
        d.line([pt(24,49),pt(76,49)],fg,max(3,round(8*u)))
        d.line([pt(56,29),pt(76,49),pt(56,69)],fg,max(3,round(8*u)),joint='curve')


def marker(im,c,caption,secondary):
    d=ImageDraw.Draw(im)
    d.ellipse((87,141,106,160),fill=c['accent']);label(d,(127,130),caption,35,650,c['ink'])
    d.text((985,130),secondary,font=font(34),fill=c['sub'],anchor='rt')
    d.line((87,199,989,199),c['progress'],2)


def footer(im,c,t,duration):
    d=ImageDraw.Draw(im);w=round(900*min(1,max(0,t/duration)))
    rr(d,(90,1710,990,1720),5,c['progress'])
    if w: rr(d,(90,1710,90+w,1720),5,c['accent'])


def hook(s,c,im,compact=False):
    a=as_tile(s['title'],902,130,86 if compact else 100,c['ink'])
    b=as_tile(s['accent'],902,140,110 if compact else 128,c['accent'])
    place(im,a,88,250);place(im,b,88,371 if compact else 378)


def arrow_cta(c,s, width=900, height=132):
    im=Image.new('RGBA',(width,height));d=ImageDraw.Draw(im)
    rr(d,(0,0,width-1,height-1),40,c['accent'])
    fg='#101b37' if c['accent']=='#55f1e2' else 'white'
    tile,h=block(s['cta'],width-142,height-24,48,fg,True,32)
    place(im,tile,38,(height-h)//2+5)
    d.line((width-94,height//2,width-45,height//2),fg,6)
    d.line((width-67,height//2-21,width-45,height//2,width-67,height//2+21),fg,6,joint='curve')
    return im


def newest(s):
    return [m['at'] for m in s['messages']]


def build_phone(s,palette):
    c=THEMES[palette]; en=s.get('language')=='en'; times=newest(s); n=len(times)
    base=backdrop(palette).copy();marker(base,c,'MOBILE / CHAT' if en else 'МОБИЛЬНЫЙ / ЧАТ','01'); hook(s,c,base)
    d=ImageDraw.Draw(base)
    # Concentric stage rings and a soft ground shadow are behind the device.
    for i in range(3):
        x=95+i*54; d.ellipse((x,552+i*57,985-i*54,1435-i*54),outline=mix(c['progress'],c['bg'],.30),width=3)
    shadow(base,(225,1420,860,1480),40,c['shadow'],18,40,.35)
    # A layered metallic edge, front glass and camera notch make a volumetric mockup.
    # Cached 2.5D tiles, not a 3D graphics dependency.
    @lru_cache(maxsize=7)
    def device(count, result=False):
        im=Image.new('RGBA',(575,985));d=ImageDraw.Draw(im)
        rr(d,(35,10,570,977),89,c['edge']);rr(d,(9,4,548,966),89,'#101e31',c['progress'],3)
        rr(d,(24,19,532,950),76,c['card']);rr(d,(38,33,518,936),65,c['soft'])
        rr(d,(190,46,370,83),18,'#101e31');d.ellipse((343,57,356,70),fill='#526881')
        rr(d,(57,111,499,223),43,c['card']);status_icon(d,78,134,64,c['highlight'],c['card'],'check' if result else 'chat')
        if result:
            label(d,(161,148),'READY' if en else 'ГОТОВО',38,306,'white')
        else:
            text,_=block(s['channel'],306,80,40,'white',True,30);place(im,text,161,134)
        if result:
            for i in range(3):
                y=284+i*168;rr(d,(62,y,492,y+134),30,c['final'],c['progress'],2)
                status_icon(d,83,y+30,72,c['highlight'],c['card'],'check')
                for j,w in enumerate((220,148)):rr(d,(179,y+45+j*33,179+w,y+57+j*33),6,c['progress'])
        else:
            # Abstract conversation trace; the real message is the readable foreground card.
            for i in range(min(count,5)):
                m=s['messages'][count-min(count,5)+i]; y=263+i*115
                width=320 if i%2==0 else 363;x=490-width if m['me'] else 64
                rr(d,(x,y,x+width,y+90),23,c['reply'] if m['me'] else c['incoming'])
                color=mix('white',c['reply'],.38) if m['me'] else c['progress']
                for j,w in enumerate((width-50,width*.56)):rr(d,(x+23,y+24+j*26,x+23+int(w),y+36+j*26),6,color)
        rr(d,(197,909,369,919),5,c['edge'])
        return im.rotate(-9,Image.Resampling.BICUBIC,expand=True)

    def float_card(m,i):
        top=c['accent'] if m['me'] else c['card']; fg='#0d2236' if top==c['accent'] and palette=='neon' else 'white'
        text,th=block(m['t'],746,300,67,c['ink'],True,40)
        h=th+164; im=Image.new('RGBA',(854,h+30));d=ImageDraw.Draw(im)
        rr(d,(11,16,853,h+29),50,mix(c['shadow'],c['progress'],.35))
        rr(d,(0,0,842,h),50,c['final'],c['progress'],3)
        status_icon(d,30,27,64,c['highlight'] if m['me'] else c['accent'],c['card'] if m['me'] or palette=='neon' else 'white','arrow' if m['me'] else 'chat')
        label(d,(111,42),('BUSINESS' if m['me'] else 'CUSTOMER') if en else ('БИЗНЕС' if m['me'] else 'КЛИЕНТ'),34,625,c['sub'])
        d.text((808,42),f'{i+1:02d}/{n:02d}',font=font(33),fill=c['sub'],anchor='rt')
        place(im,text,35,112)
        return im
    cards=[float_card(m,i) for i,m in enumerate(s['messages'])]
    result=backdrop(palette).copy();marker(result,c,'REQUEST / READY' if en else 'ЗАЯВКА / ГОТОВА','02')
    place(result,as_tile(s['summary'],900,126,82,c['ink']),89,250)
    place(result,as_tile(s['result'],900,135,105,c['accent']),89,366)
    final_notes=[]
    for val in s['details']:
        tile=Image.new('RGBA',(712,140));d=ImageDraw.Draw(tile);rr(d,(0,0,711,139),32,c['final'],c['progress'],2);status_icon(d,20,23,92,c['highlight'],c['card'],'check')
        text,h=block(val,561,110,52,c['ink'],True,32);place(tile,text,132,(140-h)//2+4);final_notes.append(tile)
    cta=arrow_cta(c,s)
    result_device=device(n,True).resize((515,795),Image.Resampling.LANCZOS)

    def chat(t):
        im=base.copy();i=bisect_right(times,t)-1;p=ease((t+.2)/.65)
        dev=device(i+1);x=245+10*math.sin(1.7*t)-20*(1-p); y=518+10*math.sin(1.35*t)+90*(1-p)
        place(im,dev,x,y,p)
        if i>=0:
            g=ease((t-times[i])/.38);tile=cards[i]
            # Alternate the foreground card, with a slow float and a firm entrance.
            x=(91 if not s['messages'][i]['me'] else 139)+(1-g)*(68 if s['messages'][i]['me'] else -68)
            y=1070-tile.height*.46+12*math.sin(t*2)+70*(1-g)
            place(im,tile,x,y,g)
        return im

    def end(t,dt):
        im=result.copy();p=ease(dt/.50)
        place(im,result_device,520+65*(1-p),564-8*math.sin(dt*2.0),p)
        for i,tile in enumerate(final_notes):
            a=ease((dt-.25-i*.18)/.42);place(im,tile,90-52*(1-a),650+i*185,a)
        a=ease((dt-.95)/.4);place(im,cta,90,1490+40*(1-a),a)
        return im
    return transition(s,c,chat,end)


def build_kinetic(s,palette):
    c=THEMES[palette]; en=s.get('language')=='en'; times=newest(s); n=len(times)
    # Editorial lettering on a flat stage: no phone, app UI or chat bubbles.
    base=Image.new('RGB',(1080,1920),c['bg']);d=ImageDraw.Draw(base)
    d.rectangle((0,0,1080,16),fill=c['accent']);marker(base,c,'TYPE / STORY' if en else 'ТЕКСТ / ИСТОРИЯ','01')
    place(base,as_tile(s['title'],900,119,78,c['ink']),88,254)
    place(base,as_tile(s['accent'],900,127,99,c['accent']),88,360)
    d.line((90,515,990,515),c['progress'],3);d.line((90,1534,990,1534),c['progress'],3)
    label(d,(90,1580),s['channel'],37,900,c['sub'],False)
    texts=[]
    for m in s['messages']:
        f,lines,step=fitted(m['t'],900,670,108,True,45,.15)
        tiles=[]
        for line in lines:
            tile=Image.new('RGBA',(900,step));ImageDraw.Draw(tile).text((0,0),line,font=f,fill=c['ink'],anchor='lt');tiles.append(tile)
        texts.append((tiles,step))
    result=Image.new('RGB',(1080,1920),c['card']);d=ImageDraw.Draw(result)
    d.rectangle((0,0,1080,18),fill=c['highlight']);d.ellipse((87,141,106,160),fill=c['highlight'])
    label(d,(127,130),'RESULT / 02' if en else 'РЕЗУЛЬТАТ / 02',35,700,'white')
    d.line((90,199,990,199),c['edge'],2)
    title=as_tile(s['summary'],900,180,90,'white')
    res,rh=block(s['result'],900,350,137,c['highlight'],True,50)
    detailtiles=[block(v,785,135,61,'white',True,36)[0] for v in s['details']]
    cta=arrow_cta(c,s)

    def chat(t):
        im=base.copy();i=bisect_right(times,t)-1
        if i<0: return im
        d=ImageDraw.Draw(im);m=s['messages'][i];p=ease((t-times[i])/.34)
        # Sweep in a large numbered index and the current quote on opposite axes.
        caption=('BUSINESS' if m['me'] else 'CUSTOMER') if en else ('БИЗНЕС' if m['me'] else 'КЛИЕНТ')
        fg='#101b37' if palette=='neon' else 'white'
        rr(d,(88,589,391,666),32,c['accent']); label(d,(115,608),caption,38,252,fg)
        d.text((994,590),f'{i+1:02d} / {n:02d}',font=font(43),fill=c['sub'],anchor='rt')
        tiles,step=texts[i]; h=len(tiles)*step
        # Individual lines enter in quick succession, with alternating slide directions.
        y=735+max(0,(670-h)//2)
        stagger=min(.07,.20/max(1,len(tiles)-1))
        for j,tile in enumerate(tiles):
            a=ease((t-times[i]-j*stagger)/.27)
            place(im,tile,90+(1-a)*(65 if j%2==0 else -65),y+j*step+35*(1-a),a)
        rr(d,(90,1453,90+max(8,int(900*p)),1466),6,c['accent'])
        return im
    def end(t,dt):
        im=result.copy();p=ease(dt/.4)
        place(im,title,90,245+40*(1-p),p)
        a=ease((dt-.10)/.42);place(im,res,90,430+60*(1-a),a)
        d=ImageDraw.Draw(im)
        for i,tile in enumerate(detailtiles):
            a=ease((dt-.3-i*.16)/.37);y=850+i*190
            if a:
                rr(d,(90,y+11,150,y+71),20,c['highlight']);d.line([(106,y+42),(119,y+54),(137,y+30)],c['card'],6,joint='curve')
                place(im,tile,183+45*(1-a),y,a);d.line((90,y+143,990,y+143),c['edge'],2)
        a=ease((dt-.9)/.38);place(im,cta,90,1490+40*(1-a),a)
        return im
    return transition(s,c,chat,end)


def build_flow(s,palette):
    c=THEMES[palette]; en=s.get('language')=='en';times=newest(s)
    base=backdrop(palette).copy();marker(base,c,'WORKFLOW / 01' if en else 'СХЕМА / 01','01');hook(s,c,base,True)
    box_x=190;box_w=800;ys=(560,870,1180); height=266
    # The message itself is positioned in the corresponding stage. Icons and
    # directional links animate, so the path of a request is visible at a glance.
    msgtiles=[block(m['t'],box_w-84,164,50,c['ink'],True,34)[0] for m in s['messages']]
    labels=('CUSTOMER','BUSINESS','RESULT') if en else ('КЛИЕНТ','БИЗНЕС','РЕЗУЛЬТАТ')
    placeholders=('Waiting for a message','Waiting for a reply','Details at the end') if en else ('Ожидаем сообщение','Ожидаем ответ','Детали в финале')
    placeholder_tiles=[as_tile(v,box_w-84,152,42,c['sub'],False) for v in placeholders]
    detailtiles=[block(v,box_w-130,94,48,c['ink'],True,32)[0] for v in s['details']]
    cta=arrow_cta(c,s)
    result=backdrop(palette).copy();marker(result,c,'WORKFLOW / 02' if en else 'СХЕМА / 02','02')
    place(result,as_tile(s['summary'],900,120,86,c['ink']),88,250);place(result,as_tile(s['result'],900,130,105,c['accent']),88,371)

    def node(im, i, active, filled, tile, p=1):
        y=ys[i];d=ImageDraw.Draw(im); outline=c['accent'] if active else c['progress']
        rr(d,(box_x,y,box_x+box_w,y+height),44,c['final'],outline,5 if active else 2)
        status_icon(d,89,y+32,77,c['highlight'] if filled else c['soft'],c['card'] if filled else c['sub'],('chat','arrow','check')[i])
        label(d,(box_x+32,y+24),labels[i],34,box_w-64,c['accent'] if active else c['sub'])
        place(im,tile,box_x+32+28*(1-p),y+87,p)
        if i<2:
            # Colored connector, arrowhead and traveling bright dot.
            x=128; a=y+116; b=ys[i+1]+19
            d.line((x,a,x,b),outline,7)
            d.line((x-13,b-16,x,b,x+13,b-16),outline,6,joint='curve')
        return None

    def chat(t):
        im=base.copy();i=bisect_right(times,t)-1; latest=[-1,-1]
        for j in range(i+1):latest[int(s['messages'][j]['me'])]=j
        active=int(s['messages'][i]['me']) if i>=0 else 0
        for k in range(2):
            j=latest[k];p=ease((t-times[j])/.35) if j>=0 else 1
            node(im,k,active==k,j>=0,msgtiles[j] if j>=0 else placeholder_tiles[k],p)
        node(im,2,False,False,placeholder_tiles[2])
        if i>=0 and active==1 and t-times[i]<.65:
            p=ease((t-times[i])/.65); y=ys[0]+116+(ys[1]+18-ys[0]-116)*p
            ImageDraw.Draw(im).ellipse((116,y-12,140,y+12),fill=c['highlight'],outline=c['card'],width=2)
        return im

    def end(t,dt):
        im=result.copy();d=ImageDraw.Draw(im)
        # The result expands to a checklist instead of leaving empty message nodes.
        rr(d,(190,560,990,1445),56,c['final'],c['accent'],3)
        d.line((128,644,128,1340),c['progress'],8)
        for i,tile in enumerate(detailtiles):
            y=672+i*228;a=ease((dt-.17-i*.18)/.40)
            status_icon(d,89,y,77,c['highlight'] if a>.4 else c['soft'],c['card'],'check')
            if i<len(detailtiles)-1:d.line((229,y+165,948,y+165),c['progress'],2)
            place(im,tile,230+50*(1-a),y+30,a)
        a=ease((dt-.85)/.38);place(im,cta,90,1490+40*(1-a),a)
        return im
    return transition(s,c,chat,end)


def transition(s,c,chat,end):
    def frame(t):
        dt=t-s['finish']
        if dt<0: im=chat(t)
        else:
            im=end(t,dt)
            if dt<.38:im=Image.blend(chat(t),im,ease(dt/.38))
        footer(im,c,t,s['duration']);return im
    return frame


def build_motion(s):
    palette=s.get('style','tech')
    if palette=='classic': palette='tech'
    return {'phone':build_phone,'kinetic':build_kinetic,'flow':build_flow}[s['layout']](s,palette)
