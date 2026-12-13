"""Run with: python -m unittest discover -s tests -p test_occlusion.py"""
import ast
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("occlusion", ROOT/"renderers/occlusion.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
clip = module.clip_bbox_against_occluders


def overlap(a, b):
    return (max(a['x'], b['x']) < min(a['x']+a['width'], b['x']+b['width'])
            and max(a['y'], b['y']) < min(a['y']+a['height'], b['y']+b['height']))


class OcclusionTests(unittest.TestCase):
    box = dict(x=0, y=0, width=100, height=100)

    def test_internal_cover(self):
        cover=dict(x=30,y=30,width=40,height=40)
        result=clip(self.box,[cover])
        self.assertFalse(overlap(result,cover))
        self.assertEqual(result['width']*result['height'],3000)

    def test_bottom_edge(self):
        self.assertEqual(clip(self.box,[dict(x=0,y=70,width=100,height=40)]),
                         dict(x=0,y=0,width=100,height=70))

    def test_full_cover(self):
        self.assertIsNone(clip(self.box,[self.box]))

    def test_disjoint(self):
        self.assertEqual(clip(self.box,[dict(x=200,y=200,width=10,height=10)]),self.box)

    def test_multiple_covers(self):
        covers=[dict(x=20,y=20,width=50,height=30),dict(x=50,y=60,width=60,height=50)]
        result=clip(self.box,covers)
        self.assertTrue(all(not overlap(result,c) for c in covers))

    def test_grid_of_covers(self):
        for x in range(-20,121,20):
            for y in range(-20,121,20):
                cover=dict(x=x,y=y,width=40,height=40)
                result=clip(self.box,[cover])
                if result:
                    self.assertFalse(overlap(result,cover))
                    self.assertGreater(result['width'],0)
                    self.assertGreater(result['height'],0)

if __name__ == '__main__': unittest.main()
