"""Phrase-aligned captions; word positions estimated inside measured speech clips."""
from bisect import bisect_right
from PIL import Image,ImageDraw
from scene import font
from layout import wrap

def narration(spec):
    return [m['t'] for m in spec['messages']]+['. '.join([spec['summary'],spec['result'],*spec['details'],spec['cta']])]

def cues(spec, clips=None):
    rows=narration(spec)
    starts=[m['at'] for m in spec['messages']]+[spec['finish']]
    ends=starts[1:]+[spec['duration']]
    result=[]
    for i,(text,start,end) in enumerate(zip(rows,starts,ends)):
        if clips is not None:end=min(end,start+clips[i]['duration'])
        words=text.split()
        groups=[words[k:k+3] for k in range(0,len(words),3)]
        weights=[sum(max(1,len(w.strip('.,!?—'))) for w in group) for group in groups]
        total=sum(weights);elapsed=0
        for group,weight in zip(groups,weights):
            a=start+(end-start)*elapsed/total;elapsed+=weight
            b=start+(end-start)*elapsed/total
            if round(b,3)>round(a,3):result.append({'start':round(a,3),'end':round(b,3),'text':' '.join(group)})
    return result

def overlay(frame,s):
    data=s.get('captions') or cues(s)
    times=[x['start'] for x in data]
    def draw(t):
        src=frame(t);im=Image.new('RGB',(1080,1920),'#0c182b')
        im.paste(src.resize((960,1707),Image.Resampling.BILINEAR),(60,-85))
        i=bisect_right(times,t)-1
        if i>=0 and t<data[i]['end']:
            d=ImageDraw.Draw(im);words=data[i]['text'].split()
            f=font(76,True)
            while max((f.getlength(w) for w in words),default=0)>880 or len(wrap(data[i]['text'],f,884))>2:
                f=font(max(24,f.size-4),True)
                if f.size<=24:break
            lines=wrap(data[i]['text'],f,884)
            h=len(lines)*(f.size+12)+42;y=1510+(205-h)//2
            d.rounded_rectangle((64,y,1016,y+h),radius=37,fill='#172b46',outline='#426283',width=2)
            d.rounded_rectangle((86,y+16,96,y+h-16),radius=5,fill='#baff54')
            for j,line in enumerate(lines):
                d.text((540,y+21+j*(f.size+12)),line,font=f,fill='#f8fcff',anchor='mt')
        return im
    return draw
