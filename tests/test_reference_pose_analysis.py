import unittest
import cv2
import numpy as np
from tools.analyze_reference_pose import _assign_ids, _camera_from_background

class Landmark:
    def __init__(self,x,y,visibility=0.95):
        self.x=x; self.y=y; self.visibility=visibility

class PoseTrackingTests(unittest.TestCase):
    def test_centroid_tracker_keeps_id_for_small_motion(self):
        tracks={}; poses=[[Landmark(.4,.5),Landmark(.5,.5)]]
        assigned,next_id=_assign_ids(poses,tracks,1)
        first=assigned[0]
        moved=[[Landmark(.405,.505),Landmark(.505,.505)]]
        assigned,next_id=_assign_ids(moved,tracks,next_id)
        self.assertEqual(assigned[0],first)
        self.assertEqual(next_id,2)

    def test_background_camera_estimator_returns_confidence_fields(self):
        rng=np.random.default_rng(7)
        a=(rng.random((427,240))*255).astype(np.uint8)
        matrix=np.float32([[1,0,2],[0,1,1]])
        b=cv2.warpAffine(a,matrix,(240,427))
        mask=np.zeros_like(a)
        result=_camera_from_background(a,b,mask,mask,2.0)
        self.assertTrue(result["available"])
        self.assertIn("confidence",result)
        self.assertIn("camera_dx_source_px_frame",result)
        self.assertAlmostEqual(result["camera_dx_source_px_frame"],4.0,delta=1.5)

if __name__=="__main__":
    unittest.main()
