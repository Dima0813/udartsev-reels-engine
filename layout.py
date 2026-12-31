"""Chat layout adapted from the studio: measure words, size bubbles, scroll."""
import math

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
    if s.get('layout', 'chat') not in ('chat', 'classic', 'phone', 'kinetic', 'flow'):
        raise ValueError('Unknown motion layout')
    if s.get('style', 'tech') not in ('tech', 'neon', 'studio', 'classic'):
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

def scroll(heights, available):
    return max(0, sum(heights) - available)

