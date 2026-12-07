CAM_MODE = "dual"
CAM_ID_L, CAM_ID_R = 1, 2
CAM_ID = 1
FRAME_W, FRAME_H = 1280, 720
WORK_W = 960

CHESSBOARD = (9, 6)
SQUARE_MM = 25.0
CALIB_DIR = "data/calib"
CALIB_FILE = "data/stereo_calib.npz"

SGBM_NUM_DISP = 64
SGBM_BLOCK = 5

HOG_CONF = 0.5
HOG_WIN_STRIDE = (8, 8)
HOG_PADDING = (8, 8)
HOG_SCALE = 1.05
HOG_TRIM_Y = 0.125
HOG_TRIM_X = 0.25
HOG_MERGE = 0.0

DISP_TOL = 0.15                   

MONO_METHOD = "ground"
CAM_HEIGHT_MM = 1150
REF_HEIGHT_MM = 1650

RESULTS_DIR = "results"

HSV_FILE = "data/hsv_range.json"  
OBJ_MIN_AREA = 300                
OBJ_NEAR_PERSON = True
OBJ_MAX_DZ = 800
GT_FILE = "data/ground_truth.json"