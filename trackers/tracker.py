import sys
import os
import pathlib

# Add paths for imports
current_dir = pathlib.Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(parent_dir))

from AnnotationDrawer import AnnotationDrawer
from ObjectDetector import ObjectDetector
from ObjectTracker import ObjectTracker
from utils import get_foot_position, get_center_of_bbox


class Tracker:
    def __init__(self, model_path):
        self.detector = ObjectDetector(model_path)
        self.tracker = ObjectTracker()
        self.drawer = AnnotationDrawer()

    def detect_frames(self, frames):
        return self.detector.detect_frames(frames)

    def get_object_tracks(self, frames, read_from_stub=False, stub_path=None):
        detections = self.detect_frames(frames)
        return self.tracker.get_object_tracks(frames, detections, read_from_stub, stub_path)
    
    def add_position_to_tracks(self, tracks):
        """Add foot position to tracks for all objects"""
        for object_name, object_tracks in tracks.items():
            for frame_num, track in enumerate(object_tracks):
                for track_id, track_info in track.items():
                    bbox = track_info.get('bbox')
                    if bbox:
                        # Use foot position for players, center for ball/referees
                        if object_name == 'players':
                            position = get_foot_position(bbox)
                        else:
                            position = get_center_of_bbox(bbox)
                        tracks[object_name][frame_num][track_id]['position'] = position
    
    def draw_ellipse(self,frame,bbox,color,track_id=None):
        return self.drawer.draw_ellipse(frame,bbox,color,track_id)

    def draw_triangle(self,frame,bbox,color):
        return self.drawer.draw_triangle(frame,bbox,color)

    def draw_annotations(self,video_frames, tracks,team_ball_control):
        return self.drawer.draw_annotations(video_frames, tracks,team_ball_control)