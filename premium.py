"""Layered glass dashboard with perspective depth and live message cards."""
from bisect import bisect_right
import math
from PIL import Image,ImageDraw,ImageFilter
from visual import THEMES,backdrop,rr,mix,place
from motion import as_tile,block,marker,hook,build_motion
from scene import ease,font

def build_glass(s):
    palette=s.get('style','tech');palette=palette if palette in THEMES else 'tech'
    c=THEMES[palette];en=s.get('language')=='en';start=s.get('scene_start',0)
    base=backdrop(palette).copy();marker(base,c,'LIVE / WORKSPACE' if en else '01 / ВХОДЯЩИЕ','01');hook(s,c,base,True)
    d=ImageDraw.Draw(base)
    # Ground plane and orbital guides create real screen depth.
    for i in range(7):
        y=1050+i*72;d.line((100,y,980,y),fill=mix(c['progress'],c['bg'],.45),width=2)
    for x in range(-400,1500,170):d.line((540+(x-540)*.18,1020,x,1510),fill=mix(c['progress'],c['bg'],.45),width=2)
    for k in range(3):d.ellipse((140+k*40,530+k*52,940-k*40,1370-k*36),outline=mix(c['accent'],c['bg'],.68),width=3)
    # Pre-render independent glass surfaces; inexpensive animation thereafter.
    panel=Image.new('RGBA',(695,650));p=ImageDraw.Draw(panel)
    rr(p,(12,20,685,648),54,c['edge']);rr(p,(0,0,673,626),54,c['card'],c['progress'],4)
    rr(p,(42,40,630,126),30,c['window'])
    for i,col in enumerate((c['highlight'],c['accent'],c['progress'])):p.ellipse((67+i*42,69,87+i*42,89),fill=col)
    p.text((615,81),'LIVE',font=font(30,True),anchor='rm',fill=c['highlight'])
    for y,width in ((180,470),(270,390),(360,510),(450,320)):
        rr(p,(47,y,110,y+62),18,c['reply']);rr(p,(130,y+4,130+width,y+23),10,c['progress']);rr(p,(130,y+37,130+width*.62,y+50),6,c['edge'])
    cards=[]
    for i,m in enumerate(s['messages']):
        tile=Image.new('RGBA',(780,220));q=ImageDraw.Draw(tile)
        rr(q,(10,17,779,219),39,c['edge']);rr(q,(0,0,766,202),39,c['final'],c['progress'],3)
        rr(q,(27,27,73,73),14,c['reply'] if m['me'] else c['highlight'])
        place(tile,as_tile('БИЗНЕС' if m['me'] else 'КЛИЕНТ',620,42,29,c['sub'],minimum=25),93,29)
        place(tile,as_tile(m['t'],690,105,47,c['ink'],minimum=22),34,78)
        cards.append(tile)
    finish=build_motion({**s,'layout':'flow'})
    times=[m['at'] for m in s['messages']]
    def frame(t):
        if t>=s['finish']:return finish(t)
        im=base.copy();q=t-start;d=ImageDraw.Draw(im)
        # Backplate layers, with parallax, slight rotation and depth separation.
        dy=round(18*math.sin(q*2.7));angle=-9+3*math.sin(q*1.35)
        for k in (3,2,1):
            x=200+k*27;y=660-k*42+dy
            pp=[(x,y+60),(x+647,y),(x+647,y+580),(x,y+640)]
            d.polygon(pp,fill=mix(c['edge'],c['bg'],.38+k*.13),outline=mix(c['accent'],c['bg'],.44),width=3)
        rotated=panel.rotate(angle,Image.Resampling.BICUBIC,expand=True)
        place(im,rotated,round(550-rotated.width/2),620+dy)
        # A visible beam of activity moves across the wireframe.
        d=ImageDraw.Draw(im);a=q*1.7
        for k in range(3):
            x=540+375*math.cos(a+k*2.1);y=935+323*math.sin(a+k*2.1)
            d.ellipse((x-9,y-9,x+9,y+9),fill=c['highlight'],outline=c['accent'],width=3)
        i=bisect_right(times,t)-1
        if i>=0:
            p=ease((t-times[i])/.38);place(im,cards[i],150+round(70*(1-p)),1240+round(45*(1-p)),p)
        else:
            place(im,as_tile('В ожидании сообщения' if not en else 'Waiting for message',825,100,44,c['sub']),130,1300)
        d=ImageDraw.Draw(im);d.line((90,1600,990,1600),fill=c['progress'],width=7);d.line((90,1600,90+int(900*t/s['duration']),1600),fill=c['accent'],width=7)
        return im
    return frame
