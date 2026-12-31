"""A deterministic scene timeline with cuts, dissolves and slide transitions."""
from bisect import bisect_right
from PIL import Image
from scene import ease


def build_timeline(spec,asset_root,build_single):
    scenes=spec['scenes']; times=[s['at'] for s in scenes]; frames=[]
    for sc in scenes:
        copy={**spec,'layout':sc['layout'],'style':sc.get('style',spec.get('style','tech')),'scene_start':sc['at']}
        copy.pop('scenes',None)
        if 'asset' in sc:copy['asset']=sc['asset']
        frames.append(build_single(copy,asset_root))
    def frame(t):
        i=max(0,bisect_right(times,t)-1);cur=frames[i](t)
        if i==0:return cur
        mode=scenes[i].get('transition','fade');dt=t-times[i]
        if mode=='cut' or dt>=.36:return cur
        p=ease(dt/.36);old=frames[i-1](t)
        if mode=='fade':return Image.blend(old,cur,p)
        result=Image.new('RGB',cur.size);x=round(cur.width*(1-p));result.paste(old,(x-cur.width,0));result.paste(cur,(x,0));return result
    return frame
