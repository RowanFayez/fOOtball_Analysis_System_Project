import cv2


class CameraMovementDrawer:
	def __init__(self):
		# 1920 reference width
		self.reference_width = 1920

	def _scale(self, frame):
		h, w = frame.shape[:2]
		return w / self.reference_width

	def draw_camera_movement(self, frames, camera_movement_per_frame):
		for frame_num, frame in enumerate(frames):
			try:
				s = self._scale(frame)
				overlay = frame.copy()
				box_w = int(500 * s)
				box_h = int(100 * s)
				cv2.rectangle(overlay, (0, 0), (box_w, box_h), (255, 255, 255), -1)
				alpha = 0.6
				cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

				x_movement, y_movement = camera_movement_per_frame[frame_num]
				font_scale = max(0.4, 1.0 * s)
				thickness = max(1, int(3 * s))
				frame = cv2.putText(frame, f"Camera Movement X: {x_movement:.2f}", (10, int(30 * s)), cv2.FONT_HERSHEY_SIMPLEX, font_scale,(0, 0, 0), thickness)
				frame = cv2.putText(frame, f"Camera Movement Y: {y_movement:.2f}", (10, int(60 * s)), cv2.FONT_HERSHEY_SIMPLEX, font_scale,(0, 0, 0), thickness)
			except:
				continue

		return frames  

