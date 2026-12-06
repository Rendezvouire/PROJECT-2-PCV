import cv2, numpy as np
import config as C

class DisparityEstimator:
    def __init__(self, num_disp=C.SGBM_NUM_DISP, block=C.SGBM_BLOCK):
        self.sgbm = cv2.StereoSGBM_create(
            minDisparity=0, numDisparities=num_disp, blockSize=block,
            P1=8 * block * block, P2=32 * block * block,
            disp12MaxDiff=1, uniquenessRatio=10,
            speckleWindowSize=100, speckleRange=2,
            mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)

    def compute(self, gL, gR):
        return self.sgbm.compute(gL, gR).astype(np.float32) / 16.0   # disparity (px)