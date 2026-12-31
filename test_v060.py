import unittest
from pathlib import Path
from PIL import ImageChops
from brief import compile_brief
from scene import build
from voice import retime
from layout import check

class TestBrief(unittest.TestCase):
    def setUp(self):
        self.s=compile_brief('Тема: Автосервис\nПроблема: Мастер занят\nРешение: Собрать заявку\nПризыв: Напишите нам')
    def test_brief_preserves_facts(self):
        self.assertEqual(self.s['title'],'Автосервис')
        self.assertEqual(self.s['messages'][0]['t'],'Мастер занят')
        self.assertEqual(self.s['messages'][1]['t'],'Собрать заявку')
        self.assertEqual(self.s['cta'],'Напишите нам')
        self.assertEqual(len(self.s['scenes']),5)
    def test_glass_and_captions(self):
        f=build(self.s);im=f(2)
        self.assertEqual(im.size,(1080,1920))
        other=build({**self.s,'caption_enabled':False})(2)
        self.assertIsNotNone(ImageChops.difference(im,other).getbbox())
    def test_measured_captions(self):
        clips=[{'id':str(i)*32,'duration':2.2} for i in range(1,6)]
        s=retime(self.s,clips)
        check(s)
        self.assertAlmostEqual(s['captions'][0]['start'],.4)
        self.assertAlmostEqual(s['captions'][-1]['end'],s['finish']+2.2)
    def test_blank_brief_rejected(self):
        with self.assertRaises(ValueError):compile_brief('   ')
