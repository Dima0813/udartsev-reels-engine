import io
import json
import tempfile
import threading
import unittest
from urllib.request import build_opener, ProxyHandler, Request
from urllib.error import HTTPError
from PIL import Image
from editor import EditorServer

class TestEditor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.server = EditorServer(0, cls.temp.name)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.opener = build_opener(ProxyHandler({}))

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.temp.cleanup()

    def post(self, endpoint, data, origin=None):
        request = Request(self.server.origin + endpoint, data=json.dumps(data).encode(),
                          headers={'Origin': origin or self.server.origin, 'Content-Type': 'application/json'})
        with self.opener.open(request,timeout=5) as response:
            return response.read()

    def demo(self):
        with self.opener.open(self.server.origin + '/api/demo', timeout=5) as response:
            return json.load(response)

    def test_preview_edited_scenario(self):
        scenario = self.demo()
        scenario['title'] = 'New request'
        scenario['language'] = 'en'
        a = self.post('/api/preview', {'spec': scenario, 'at': scenario['finish']-.1})
        b = self.post('/api/preview', {'spec': scenario, 'at': scenario['finish']+1.5})
        self.assertNotEqual(a,b)
        with Image.open(io.BytesIO(a)) as image:
            self.assertEqual(image.size,(360,640))

    def test_theme_selection_reaches_renderer(self):
        scenario=self.demo()
        scenario['style']='tech'
        a=self.post('/api/preview', {'spec':scenario,'at':9})
        scenario['style']='neon'
        b=self.post('/api/preview', {'spec':scenario,'at':9})
        self.assertNotEqual(a,b)
        scenario['style']='invalid'
        with self.assertRaises(HTTPError) as raised:
            self.post('/api/preview', {'spec':scenario,'at':9})
        self.assertEqual(raised.exception.code,400)

    def test_motion_layout_selection_reaches_renderer(self):
        scenario=self.demo();scenario['style']='tech'
        scenario['layout']='phone'
        a=self.post('/api/preview',{'spec':scenario,'at':6.3})
        scenario['layout']='kinetic'
        b=self.post('/api/preview',{'spec':scenario,'at':6.3})
        self.assertNotEqual(a,b)
        scenario['layout']='invalid'
        with self.assertRaises(HTTPError) as raised:
            self.post('/api/preview',{'spec':scenario,'at':6.3})
        self.assertEqual(raised.exception.code,400)

    def test_foreign_origin_rejected(self):
        with self.assertRaises(HTTPError) as raised:
            self.post('/api/render', {'spec': self.demo()},'https://example.com')
        self.assertEqual(raised.exception.code,403)
        self.assertEqual(self.server.status()['state'],'idle')

    def test_invalid_scenario_does_not_render(self):
        s = self.demo()
        s['duration'] = 1
        with self.assertRaises(HTTPError) as raised:
            self.post('/api/render',{'spec': s})
        self.assertEqual(raised.exception.code,400)
        self.assertEqual(self.server.status()['state'],'idle')
