"""Chat layout adapted from the studio: measure words, size bubbles, scroll."""
import math, re

LAYOUTS=('chat', 'classic', 'phone', 'kinetic', 'flow', 'mesh', 'character', 'media', 'glass')
STYLES=('tech', 'neon', 'studio', 'classic')
ASSET_ID=re.compile(r'^[0-9a-f]{32}$')

def wrap(text, font, limit):
    lines, line = [], ''
    for word in text.split():
        trial = (line + ' ' + word).strip()
        if font.getlength(trial) <= limit:
            line = trial
            continue
        if line:
            lines.append(line)
        line = ''
        for letter in word:
            if font.getlength(line + letter) > limit:
                lines.append(line)
                line = ''
            line += letter
    return lines + [line]

def check(s):
    if s.get('layout', 'chat') not in LAYOUTS:
        raise ValueError('Unknown motion layout')
    if s.get('style', 'tech') not in STYLES:
        raise ValueError('Unknown visual style')
    if s.get('language', 'ru') not in ('ru', 'en'):
        raise ValueError('Section language must be ru or en')
    def time(t):
        if type(t) not in (int, float) or not math.isfinite(t) or not 0 <= t <= 90:
            raise ValueError('Times must be within 0..90 seconds')
        return t
    def label(t):
        if not isinstance(t, str) or not t.strip() or len(t)>240 or not t.isprintable():
            raise ValueError('Use short, nonempty, single-line strings')
    for key in ('title','accent','channel','summary','result','cta'):
        label(s[key])
    if not isinstance(s['details'], list) or not 1 <= len(s['details']) <= 3:
        raise ValueError('Use 1 to 3 details')
    for item in s['details']:
        label(item)
    if not isinstance(s['messages'], list) or not s['messages']:
        raise ValueError('No messages')
    prev = -1
    for m in s['messages']:
        label(m['t'])
        if type(m['me']) is not bool or time(m['at']) < prev + .5:
            raise ValueError('Use true/false and space messages by at least 0.5 s')
        prev = m['at']
    if time(s['finish']) < prev + 1 or time(s['duration']) < s['finish'] + 2:
        raise ValueError('Leave 1 s after last message and 2 s for the final card')
    def asset_id(v):
        if not isinstance(v,str) or not ASSET_ID.fullmatch(v):raise ValueError('Select an imported media file')
    scenes=s.get('scenes',[])
    if not isinstance(scenes,list) or len(scenes)>24:raise ValueError('Use up to 24 scenes')
    prev=-1
    for i,sc in enumerate(scenes):
        at=time(sc['at'])
        if (i==0 and at!=0) or at<prev+.5 or at>s['duration']-.5:raise ValueError('Scenes start at 0, are at least 0.5 s apart and end within the reel')
        if sc.get('layout') not in LAYOUTS or sc.get('style','tech') not in STYLES:raise ValueError('Unknown scene layout or palette')
        if sc.get('transition','fade') not in ('cut','fade','slide'):raise ValueError('Unknown transition')
        if sc['layout']=='media':asset_id(sc.get('asset'))
        prev=at
    if not scenes and s.get('layout')=='media':asset_id(s.get('asset'))
    if type(s.get('caption_enabled',False)) is not bool:raise ValueError('Invalid captions option')
    caps=s.get('captions',[])
    if not isinstance(caps,list) or len(caps)>1000:raise ValueError('Invalid captions')
    prev=-1
    for cue in caps:
        a,b=time(cue['start']),time(cue['end']);label(cue['text'])
        if a<prev or b<=a or b>s['duration']+.001:raise ValueError('Caption timing outside timeline')
        prev=b
    voice=s.get('voice',[])
    if not isinstance(voice,list) or len(voice)>181:raise ValueError('Invalid voice segments')
    for clip in voice:
        asset_id(clip.get('asset'));at=time(clip['at'])
        if at>=s['duration']:raise ValueError('Voice starts outside the clip')


def scroll(heights, available):
    return max(0, sum(heights) - available)

