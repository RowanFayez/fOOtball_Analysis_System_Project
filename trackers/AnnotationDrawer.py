import numpy as np
import cv2
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import get_center_of_bbox, get_bbox_width


class AnnotationDrawer:
    def __init__(self):
        # Base sizes for 1920x1080 resolution
        self.reference_width = 1920
        
    def get_scale_factor(self, frame_width):
        """Calculate scale factor based on frame width"""
        return frame_width / self.reference_width
    
    def draw_ellipse(self,frame,bbox,color,track_id=None):
        y2 = int(bbox[3])
        x_center, _ = get_center_of_bbox(bbox)
        width = get_bbox_width(bbox)
        
        # Scale sizes based on frame width
        frame_height, frame_width = frame.shape[:2]
        scale = self.get_scale_factor(frame_width)

        cv2.ellipse(
            frame,
            center=(x_center,y2),
            axes=(int(width), int(0.35*width)),
            angle=0.0,
            startAngle=-45,
            endAngle=235,
            color = color,
            thickness=max(1, int(2 * scale)),
            lineType=cv2.LINE_4
        )

        # Scale rectangle and font sizes
        rectangle_width = int(40 * scale)
        rectangle_height = int(20 * scale)
        x1_rect = x_center - rectangle_width//2
        x2_rect = x_center + rectangle_width//2
        y1_rect = (y2- rectangle_height//2) + int(15 * scale)
        y2_rect = (y2+ rectangle_height//2) + int(15 * scale)

        if track_id is not None:
            cv2.rectangle(frame,
                          (int(x1_rect),int(y1_rect) ),
                          (int(x2_rect),int(y2_rect)),
                          color,
                          cv2.FILLED)
            
            x1_text = x1_rect + int(12 * scale)
            if track_id > 99:
                x1_text -= int(10 * scale)
            
            # Keep text readable at low resolutions
            font_scale = max(0.4, 0.6 * scale)
            thickness = max(1, int(2 * scale))
            cv2.putText(
                frame,
                f"{track_id}",
                (int(x1_text),int(y1_rect + 15 * scale)),
                cv2.FONT_HERSHEY_SIMPLEX,
                font_scale,
                (0,0,0),
                thickness
            )

        return frame

    def draw_triangle(self,frame,bbox,color):
        y= int(bbox[1])
        x,_ = get_center_of_bbox(bbox)

        frame_height, frame_width = frame.shape[:2]
        scale = self.get_scale_factor(frame_width)
        
        triangle_points = np.array([
            [x, y],
            [x-int(10*scale), y-int(20*scale)],
            [x+int(10*scale), y-int(20*scale)],
        ])
        cv2.drawContours(frame, [triangle_points],0,color, cv2.FILLED)
        cv2.drawContours(frame, [triangle_points],0,(0,0,0), max(1, int(2*scale)))

        return frame

    def draw_annotations(self,video_frames, tracks,team_ball_control):
        output_video_frames= []
        for frame_num, frame in enumerate(video_frames):
            frame = frame.copy()

            player_dict = tracks["players"][frame_num]
            ball_dict = tracks["ball"][frame_num]
            referee_dict = tracks["referees"][frame_num]

            # Draw Players
            for track_id, player in player_dict.items():
                team_color = player.get("team_color", (0,0,255))
                if isinstance(team_color, np.ndarray):
                    color = tuple(map(int, team_color))
                else:
                    color = team_color
                    
                frame = self.draw_ellipse(frame, player["bbox"], color, track_id)

                if player.get('has_ball',False):
                    frame = self.draw_triangle(frame, player["bbox"],(0,0,255))

            # Draw Referee
            for _, referee in referee_dict.items():
                frame = self.draw_ellipse(frame, referee["bbox"],(0,255,255))
            
            # Draw ball 
            for track_id, ball in ball_dict.items():
                frame = self.draw_triangle(frame, ball["bbox"],(0,255,0))

            output_video_frames.append(frame)

        return output_video_frames

    def draw_team_ball_control(self,frame,frame_num,team_ball_control):
        # draw a semi-transparent rectagle 
        overlay = frame.copy()
        
        frame_height, frame_width = frame.shape[:2]
        scale = self.get_scale_factor(frame_width)
        
        cv2.rectangle(overlay, (int(1350*scale), int(850*scale)), (int(1900*scale), int(970*scale)),(255,255,255), -1 )
        alpha = 0.4
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

        team_ball_control_till_frame = team_ball_control[:frame_num+1]
        # Get the number of time each team had ball control
        team_1_num_frames = team_ball_control_till_frame[team_ball_control_till_frame==1].shape[0]
        team_2_num_frames = team_ball_control_till_frame[team_ball_control_till_frame==2].shape[0]
        team_1 = team_1_num_frames/(team_1_num_frames+team_2_num_frames)
        team_2 = team_2_num_frames/(team_1_num_frames+team_2_num_frames)

        cv2.putText(frame, f"Team 1 Ball Control: {team_1*100:.2f}%",(int(1400*scale),int(900*scale)), cv2.FONT_HERSHEY_SIMPLEX, scale*0.5, (0,0,0), max(1, int(3*scale)))
        cv2.putText(frame, f"Team 2 Ball Control: {team_2*100:.2f}%",(int(1400*scale),int(950*scale)), cv2.FONT_HERSHEY_SIMPLEX, scale*0.5, (0,0,0), max(1, int(3*scale)))

        return frame
