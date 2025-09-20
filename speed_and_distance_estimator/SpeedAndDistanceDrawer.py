import cv2
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import get_foot_position


class SpeedAndDistanceDrawer:
    def __init__(self):
        # Base sizes for 1920x1080 resolution
        self.reference_width = 1920
        
    def get_scale_factor(self, frame_width):
        """Calculate scale factor based on frame width"""
        return frame_width / self.reference_width

    def draw_speed_and_distance(self, frames, tracks):
        for frame_num, frame in enumerate(frames):
            frame_height, frame_width = frame.shape[:2]
            scale = self.get_scale_factor(frame_width)
            
            for object, object_tracks in tracks.items():
                if object == "ball" or object == "referees":
                    continue
                    
                if frame_num >= len(object_tracks):
                    continue
                    
                for track_id, track_info in object_tracks[frame_num].items():
                    # Check if speed and distance data exists
                    speed = track_info.get('speed')
                    distance = track_info.get('distance')
                    
                    if speed is not None and distance is not None:
                        bbox = track_info.get('bbox')
                        if bbox:
                            position = get_foot_position(bbox)
                            x, y = int(position[0]), int(position[1])
                            
                            # Draw speed text with white background for visibility
                            speed_text = f"{speed:.1f} km/h"
                            distance_text = f"{distance:.1f} m"
                            
                            # Position text below the player (scale offset)
                            text_y = y + max(20, int(40 * scale))
                            font_scale = max(0.4, 0.5 * scale)
                            thickness = max(1, int(1 * scale))
                            
                            # Draw background rectangles for better visibility
                            try:
                                (text_width, text_height), _ = cv2.getTextSize(speed_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
                                cv2.rectangle(frame, (x - int(5*scale), text_y - text_height - int(5*scale)), 
                                            (x + text_width + int(5*scale), text_y + int(5*scale)), (255, 255, 255), -1)
                                cv2.putText(frame, speed_text, (x, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness)
                                
                                # Draw distance text
                                text_y += max(16, int(22 * scale))
                                (text_width, text_height), _ = cv2.getTextSize(distance_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
                                cv2.rectangle(frame, (x - int(5*scale), text_y - text_height - int(5*scale)), 
                                            (x + text_width + int(5*scale), text_y + int(5*scale)), (255, 255, 255), -1)
                                cv2.putText(frame, distance_text, (x, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness)
                            except:
                                continue

        return frames 
