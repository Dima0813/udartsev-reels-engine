"""CPU 3D geometry, illustrated presenter and local media compositions."""
from bisect import bisect_right
import math
from PIL import Image,ImageDraw
from motion import as_tile,block,marker,hook,arrow_cta,status_icon,transition
from visual import THEMES,backdrop,rr,place,shadow,mix
from scene import ease,font,label
from assets import asset_info,media_frame

# Actual 3D vertices, faces, perspective division, face-order sorting and lighting.
VERTICES=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
FACES=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]


def rotate(v,ax,ay):
    x,y,z=v; x,z=x*math.cos(ay)+z*math.sin(ay),-x*math.sin(ay)+z*math.cos(ay)
    y,z=y*math.cos(ax)-z*math.sin(ax),y*math.sin(ax)+z*math.cos(ax)
    return x,y,z


def cube(d,c,cx,cy,angle,scale=255):
    points=[rotate(v,.40,angle) for v in VERTICES]
    def project(p):
        x,y,z=p;f=5.5/(5.5-z);return (round(cx+scale*x*f),round(cy+scale*y*f))
    polys=[]
    for face in FACES:
        p=[points[j] for j in face];u=[p[1][k]-p[0][k] for k in range(3)];v=[p[2][k]-p[0][k] for k in range(3)]
        normal=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);length=math.sqrt(sum(x*x for x in normal));n=tuple(x/length for x in normal)
        if n[2]<=0:continue
        light=max(0,.35*n[0]-.45*n[1]+.81*n[2]); fill=mix(mix(c['reply'],c['card'],.45),'white',.10+.35*light)
        polys.append((sum(x[2] for x in p)/4,p,[project(x) for x in p],fill))
    for _,p,poly,fill in sorted(polys,key=lambda x:x[0]):
        d.polygon(poly,fill=fill);d.line(poly+[poly[0]],fill=mix(c['accent'],c['bg'],.48),width=5,joint='curve')
        def face_uv(u,v):return project(tuple(p[0][k]+u*(p[1][k]-p[0][k])+v*(p[3][k]-p[0][k]) for k in range(3)))
        a=[face_uv(u,v) for u,v in ((.19,.25),(.81,.25),(.81,.70),(.19,.70))]
        d.polygon(a,fill=c['card']);d.line(a+[a[0]],fill=c['accent'],width=3,joint='curve')
        for u in (.34,.5,.66):
            q=[face_uv(u+du,.48+dv) for du,dv in ((-.035,-.035),(.035,-.035),(.035,.035),(-.035,.035))];d.polygon(q,fill=c['highlight'])


def presenter(d,c,cx,cy,t,speaking):
    # Original robot character with an articulated wave, blinking visor and hover.
    cy+=12*math.sin(t*2.7)
    d.ellipse((cx-226,cy+400,cx+226,cy+449),fill=mix(c['progress'],c['bg'],.25))
    # Torso, side arm shells, luminous central panel and helmet.
    rr(d,(cx-153,cy+88,cx+153,cy+365),94,c['edge'])
    rr(d,(cx-147,cy+82,cx+147,cy+351),89,c['final'],c['progress'],4)
    rr(d,(cx-83,cy+166,cx+83,cy+286),38,c['card'])
    status_icon(d,cx-45,cy+182,90,c['highlight'],c['card'],'check' if not speaking else 'chat')
    d.line((cx,cy-177,cx,cy-230),fill=c['edge'],width=15);d.ellipse((cx-23,cy-250,cx+23,cy-204),fill=c['highlight'],outline=c['card'],width=4)
    rr(d,(cx-204,cy-116,cx-150,cy+14),26,c['accent']);rr(d,(cx+150,cy-116,cx+204,cy+14),26,c['accent'])
    rr(d,(cx-180,cy-186,cx+180,cy+96),108,c['edge'])
    rr(d,(cx-171,cy-193,cx+171,cy+80),104,c['final'],c['progress'],4)
    rr(d,(cx-130,cy-146,cx+130,cy+31),67,c['card'])
    blink=t%3.1<.13
    for dx in (-54,54):
        if blink:rr(d,(cx+dx-20,cy-64,cx+dx+20,cy-56),4,c['highlight'])
        else:rr(d,(cx+dx-20,cy-87,cx+dx+20,cy-37),18,c['highlight'])
    if speaking:
        for i in range(3):
            h=10+12*abs(math.sin(t*12-i));rr(d,(cx-20+i*15,cy-8-h/2,cx-12+i*15,cy-8+h/2),4,c['accent'])
    swing=32*math.sin(t*3) if speaking else 8*math.sin(t*2)
    d.line([(cx+125,cy+147),(cx+203,cy+205+swing),(cx+271,cy+116+swing)],fill=c['edge'],width=49,joint='curve')
    d.ellipse((cx+247,cy+88+swing,cx+303,cy+144+swing),fill=c['final'],outline=c['accent'],width=4)
    d.line([(cx-125,cy+147),(cx-198,cy+235),(cx-140,cy+281)],fill=c['edge'],width=49,joint='curve')
    d.ellipse((cx-166,cy+255,cx-111,cy+310),fill=c['final'],outline=c['accent'],width=4)


def build_extra(s,asset_root):
    palette=s.get('style','tech');palette=palette if palette in THEMES else 'tech';c=THEMES[palette];mode=s['layout'];en=s.get('language')=='en'
    start=s.get('scene_start',0);times=[m['at'] for m in s['messages']]
    title={'mesh':('3D / OBJECT','3D / ОБЪЕКТ'),'character':('PRESENTER','ПЕРСОНАЖ'),'media':('YOUR MEDIA','ВАШ МАТЕРИАЛ')}[mode]
    base=backdrop(palette).copy();marker(base,c,title[0] if en else title[1],'01');hook(s,c,base,True)
    d=ImageDraw.Draw(base)
    if mode=='mesh':
        for i in range(3):d.ellipse((105+i*55,540+i*54,975-i*55,1340-i*54),outline=mix(c['progress'],c['bg'],.28),width=3)
        shadow(base,(228,1230,852,1305),38,c['shadow'],18,35,.30)
    if mode=='media':
        if asset_root is None:raise ValueError('Import a photo or video first.')
        ident=s.get('asset');_,meta=asset_info(asset_root,ident)
        if meta['kind'] not in ('image','video'):raise ValueError('Media scene needs a photo or video')
    cards=[block(m['t'],836,235,58,c['ink'],True,34)[0] for m in s['messages']]
    result=backdrop(palette).copy();marker(result,c,'RESULT / READY' if en else 'РЕЗУЛЬТАТ / ГОТОВО','02')
    place(result,as_tile(s['summary'],900,126,82,c['ink']),89,250);place(result,as_tile(s['result'],900,135,105,c['accent']),89,370)
    details=[block(v,742,111,53,c['ink'],True,34)[0] for v in s['details']];cta=arrow_cta(c,s)

    def obj(im,t,end=False):
        d=ImageDraw.Draw(im);q=t-start
        if mode=='mesh':cube(d,c,540,890+18*math.sin(q*2),.35+q*.72,240 if not end else 192)
        elif mode=='character':presenter(d,c,516,780,t,True)
        else:
            pic=media_frame(asset_root,ident,q,900,740 if not end else 600)
            # Render with rounded clipping and a subtle border.
            mask=Image.new('L',pic.size);ImageDraw.Draw(mask).rounded_rectangle((0,0,pic.width,pic.height),55,fill=255)
            im.paste(pic,(90,555),mask);rr(d,(90,555,990,555+pic.height),55,None,c['progress'],3)

    def chat(t):
        im=base.copy();obj(im,t);i=bisect_right(times,t)-1
        if i>=0:
            p=ease((t-times[i])/.35);d=ImageDraw.Draw(im);y=1260+35*(1-p)
            rr(d,(85,y,995,y+304),46,c['final'],c['progress'],3)
            speaker=('BUSINESS' if s['messages'][i]['me'] else 'CUSTOMER') if en else ('БИЗНЕС' if s['messages'][i]['me'] else 'КЛИЕНТ')
            label(d,(125,y+26),speaker,34,810,c['accent']);place(im,cards[i],125+40*(1-p),y+79,p)
        return im
    def end(t,dt):
        im=result.copy();obj(im,t,True)
        # Overlay the result checklist on the lower foreground.
        for i,tile in enumerate(details):
            p=ease((dt-.18-i*.14)/.34);y=1080+i*129+22*(1-p)
            if p>0:
                d=ImageDraw.Draw(im);rr(d,(96,y,984,y+119),31,c['final'],c['progress'],2);status_icon(d,111,y+17,85,c['highlight'],c['card'],'check');place(im,tile,220+30*(1-p),y+25,p)
        p=ease((dt-.9)/.38);place(im,cta,90,1490+40*(1-p),p);return im
    return transition(s,c,chat,end)
