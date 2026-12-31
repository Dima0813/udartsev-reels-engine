import json, unittest
from pathlib import Path
from layout import check,wrap
from scene import build,font,BLUE
from visual import THEMES, rgb

class TestEngine(unittest.TestCase):
    def setUp(self):
        self.s=json.loads(Path(__file__).with_name('demo.json').read_text(encoding='utf8'))
        self.s['layout']='chat'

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
        for style in ('tech','neon','studio','classic'):
            with self.subTest(style=style):
                self.s['style']=style
                crop=build(self.s)(9).crop((120,1320,956,1490))
                color=rgb(BLUE if style=='classic' else THEMES[style]['reply'])
                self.assertIn(color,[c for n,c in crop.getcolors(10000) if n>1000])

    def test_styles_render_distinct_frames(self):
        hashes=set()
        for style in ('tech','neon','studio','classic'):
            self.s['style']=style
            check(self.s)
            frame=build(self.s)
            for t in (0,0.5,2.9,10.4,11,14.7):
                self.assertEqual(frame(t).size,(1080,1920))
            hashes.add(frame(9).resize((108,192)).tobytes())
            self.assertNotEqual(frame(9).tobytes(),frame(14).tobytes())
        self.assertEqual(len(hashes),4)

    def test_invalid_visual_style(self):
        self.s['style']='unknown'
        with self.assertRaises(ValueError):
            check(self.s)



    def test_motion_layouts_same_palette(self):
        images=set()
        for layout in ('phone','kinetic','flow','chat','classic'):
            self.s['layout']=layout
            check(self.s)
            frame=build(self.s)
            for t in (0,.4,.7,3.2,9.5,10.4,10.6,13.2,14.7):
                self.assertEqual(frame(t).size,(1080,1920))
            images.add(frame(6.3).resize((108,192)).tobytes())
            self.assertNotEqual(frame(6.3).tobytes(),frame(13.2).tobytes())
        self.assertEqual(len(images),5)

    def test_motion_palettes_and_language(self):
        self.s['language']='en'
        self.s['title']='New enquiry'
        for layout in ('phone','kinetic','flow'):
            self.s['layout']=layout
            for style in ('tech','neon','studio'):
                self.s['style']=style
                check(self.s)
                frame=build(self.s)
                self.assertEqual(frame(6.3).size,(1080,1920))
                self.assertEqual(frame(13.2).size,(1080,1920))

    def test_old_scenario_without_layout(self):
        self.s.pop('layout')
        check(self.s)
        self.assertEqual(build(self.s)(9).size,(1080,1920))

    def test_invalid_motion_layout(self):
        self.s['layout']='unknown'
        with self.assertRaises(ValueError):
            check(self.s)
