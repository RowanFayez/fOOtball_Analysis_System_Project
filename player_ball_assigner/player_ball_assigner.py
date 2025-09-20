import sys 
sys.path.append('../')
from utils import get_center_of_bbox, measure_distance

class PlayerBallAssigner():
    def __init__(self):
        # Base distance for 1920px width, will scale with actual resolution
        self.base_max_distance = 70
        self.reference_width = 1920
    
    def assign_ball_to_player(self,players,ball_bbox):
        ball_position = get_center_of_bbox(ball_bbox)

        # Scale distance threshold based on actual frame width
        if players:
            sample_player = next(iter(players.values()))
            frame_width = max(1920, sample_player['bbox'][2] * 2)  
            max_distance = self.base_max_distance * (frame_width / self.reference_width)
        else:
            max_distance = self.base_max_distance

        miniumum_distance = 99999
        assigned_player=-1

        for player_id, player in players.items():
            player_bbox = player['bbox']

            distance_left = measure_distance((player_bbox[0],player_bbox[-1]),ball_position)
            distance_right = measure_distance((player_bbox[2],player_bbox[-1]),ball_position)
            distance = min(distance_left,distance_right)

            if distance < max_distance:
                if distance < miniumum_distance:
                    miniumum_distance = distance
                    assigned_player = player_id

        return assigned_player