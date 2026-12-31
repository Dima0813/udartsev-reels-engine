"""Small offline, rule-based brief compiler; no AI service or invented statistics."""
import re
from layout import check

def compile_brief(text):
    if not isinstance(text,str) or not text.strip() or len(text)>2000:
        raise ValueError('Enter a brief of 1–2000 characters.')
    fields={}
    for line in text.splitlines():
        m=re.match(r'\s*(тема|бизнес|проблема|решение|призыв|topic|business|problem|solution|cta)\s*:\s*(.+)',line,re.I)
        if m:fields[m[1].lower()]=m[2].strip()
    def get(*keys,default=''):
        return next((fields[k] for k in keys if k in fields),default)
    def clean(t,n):
        t=' '.join(t.split())
        return t if len(t)<=n else t[:n-1].rsplit(' ',1)[0]+'…'
    topic=clean(get('тема','бизнес','topic','business',default=text),70)
    problem=clean(get('проблема','problem',default='Клиенту нужен ответ, а сотрудник занят.'),125)
    solution=clean(get('решение','solution',default='Уточнить запрос и передать его сотруднику.'),125)
    cta=clean(get('призыв','cta',default='Напишите в ЛС — ЗАЯВКА'),75)
    # A fictional example; user-provided claims are kept as editable text.
    messages=[
        {'at':.4,'me':False,'t':problem},
        {'at':3.5,'me':True,'t':solution},
        {'at':6.8,'me':False,'t':'Что нужно сделать дальше?'},
        {'at':9.2,'me':True,'t':'Проверить данные и выбрать следующий шаг.'},
    ]
    s={'title':topic,'accent':'От вопроса к действию','channel':'Пример обращения',
       'messages':messages,'summary':'Следующий шаг','result':'Подготовить заявку',
       'details':['Понять запрос','Уточнить детали','Передать информацию'],'cta':cta,'finish':12.5,'duration':18.5,
       'language':'ru','style':'tech','layout':'glass','caption_enabled':True,
       'scenes':[{'at':0,'layout':'glass','style':'neon','transition':'cut'},
                 {'at':3.5,'layout':'phone','style':'tech','transition':'slide'},
                 {'at':6.8,'layout':'kinetic','style':'neon','transition':'cut'},
                 {'at':9.2,'layout':'glass','style':'tech','transition':'fade'},
                 {'at':12.5,'layout':'flow','style':'tech','transition':'slide'}]}
    check(s);return s
