import json, unittest
from pathlib import Path
from layout import check,wrap
from scene import build,font,BLUE

class TestEngine(unittest.TestCase):
    def setUp(self):
        self.s=json.loads(Path(__file__).with_name('demo.json').read_text(encoding='utf8'))

    def test_bad_timing(self):
        self.s['messages'][1]['at']=0
        with self.assertRaises(ValueError):
            check(self.s)

    def test_long_word(self):
        text='Я'*35
        f=font(47)
        lines=wrap(text,f,620)
        self.assertEqual(''.join(lines),text)
        self.assertTrue(all(f.getlength(l)<=620 for l in lines))

    def test_latest_visible(self):
        self.s['messages']=[dict(at=i,me=i==8,t='Запись') for i in range(9)]
        check(self.s)
        crop=build(self.s)(9).crop((120,1320,932,1490))
        self.assertIn((17,73,234),[c for n,c in crop.getcolors(10000) if n>1000])

