import sys
import os
import pathlib

# Add current directory to sys.path for local imports
current_dir = pathlib.Path(__file__).parent
sys.path.insert(0, str(current_dir))

from speed_and_distance_estimator import SpeedAndDistance_Estimator