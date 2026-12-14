"""Offline regressions. No model requests."""
import json
import random
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from pathlib import Path

from .__main__ import Handler
from .core import BASE, TITLES, experiment, grade, prepare, question, replays


class ModelingTests(unittest.TestCase):
    def test_production(self):
        self.assertEqual(experiment(BASE), dict(A=40, B=20, profit=2200, hours=100, raw=80, verified=True))
        self.assertEqual(experiment({**BASE, 'cap':20}), dict(A=20, B=30, profit=1700, hours=70, raw=80, verified=True))

    def test_integer_check(self):
        rng=random.Random(20251423)
        for cap in [None, 0, 1, 20, 90]*4:
            p=dict(hours=rng.randint(20,180), raw=rng.randint(20,160),
                   priceA=rng.randint(5,90), priceB=rng.randint(5,90), cap=cap)
            res=experiment(p)
            optimal=max(p['priceA']*a+p['priceB']*b
                        for a in range(1+(90 if cap is None else cap)) for b in range(81)
                        if 2*a+b<=p['hours'] and a+2*b<=p['raw'])
            self.assertEqual(res['profit'],optimal)

    def test_validation(self):
        for cap in [-1, True,'10',91,1.5]:
            with self.assertRaises(ValueError):
                experiment({**BASE,'cap':cap})
        with self.assertRaises(ValueError):
            prepare(dict(mode='guide', messages=[dict(role='system', content='test')]))

    def test_materials(self):
        self.assertEqual(len(TITLES),18)
        self.assertEqual(len({question(k)['family'] for k in TITLES}),6)
        self.assertEqual(sum(grade(k)['verdict']=='可以保留' for k in TITLES),9)
        for k in TITLES:
            self.assertNotIn('reference',question(k))
            self.assertTrue(grade(k)['reference'])
        self.assertEqual(grade('G3')['status'],'原题记录冲突')
        self.assertEqual(grade('S2')['status'],'缺少必要条件')
        self.assertEqual(grade('G1')['status'],'条件充分')
        if any(replays().values()):
            self.assertEqual(sum(map(len,replays().values())),54)

    def test_web_lessons(self):
        lessons = json.loads(Path(__file__).with_name("web").joinpath("lessons.json").read_text())
        self.assertEqual(lessons["problems"], [question(key) for key in TITLES])
        self.assertEqual(lessons["base"], BASE)
        self.assertEqual(lessons["solutions"], {
            key: {**grade(key), "replay": replays()[key]} for key in TITLES
        })

    def test_lab_context(self):
        msg=prepare(dict(mode='lab', params={**BASE,'cap':20},messages=[dict(role='user', content='解释')]))
        self.assertIn('1700',msg[0]['content'])
        self.assertIn('2200',msg[0]['content'])


class ServerTests(unittest.TestCase):
    def test_local_only(self):
        with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            self.addCleanup(server.shutdown)
            url=f'http://127.0.0.1:{server.server_port}'
            req=urllib.request.Request(url+'/api/chat',data=json.dumps(
                dict(mode='guide',messages=[dict(role='user',content='问题')])).encode(),
                headers={'Content-Type':'application/json','Origin':'https://example.org'})
            with self.assertRaises(urllib.error.HTTPError) as exc:
                urllib.request.urlopen(req)
            self.assertEqual(exc.exception.code,403)
            req.add_header('Origin',url)
            with patch('classroom.__main__.stream_chat',return_value=iter(['你','好'])):
                with urllib.request.urlopen(req) as result:
                    self.assertEqual([json.loads(line) for line in result],
                                     [{'text':'你'},{'text':'好'},{'done':True}])
            server.shutdown()
