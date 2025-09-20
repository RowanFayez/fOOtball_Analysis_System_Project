import cv2
import tempfile
import os


def read_video(video_path, max_frames=None, skip_frames=1, resize_width=None):
    """Read video frames with optional skipping and resizing for efficiency."""
    cap = cv2.VideoCapture(video_path)
    frames = []
    frame_count = 0

    if not cap.isOpened():
        raise IOError(f"❌ Could not open video file: {video_path}")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Only keep every nth frame
        if frame_count % skip_frames == 0:
            if resize_width is not None:
                h, w = frame.shape[:2]
                aspect_ratio = h / w
                target_height = int(resize_width * aspect_ratio)
                frame = cv2.resize(frame, (resize_width, target_height))
            frames.append(frame)

        frame_count += 1

        # Stop if we reached max_frames
        if max_frames and len(frames) >= max_frames:
            break

    cap.release()
    return frames


def frames_to_video_bytes(frames, fps=30):
    """Convert a list of frames to MP4 video bytes using a temporary file."""
    if not frames:
        return None

    height, width = frames[0].shape[:2]

    # Create temporary file
    tmp_file_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_file:
            tmp_file_path = tmp_file.name

        # Try H.264, fallback to mp4v
        fourcc = cv2.VideoWriter_fourcc(*"avc1")
        out = cv2.VideoWriter(tmp_file_path, fourcc, fps, (width, height))

        if not out.isOpened():
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            out = cv2.VideoWriter(tmp_file_path, fourcc, fps, (width, height))

        # Write frames
        for frame in frames:
            if frame.dtype != "uint8":
                frame = frame.astype("uint8")
            out.write(frame)

        out.release()

        if not os.path.exists(tmp_file_path) or os.path.getsize(tmp_file_path) == 0:
            return None

        with open(tmp_file_path, "rb") as f:
            video_bytes = f.read()

        return video_bytes

    finally:
        if tmp_file_path and os.path.exists(tmp_file_path):
            os.remove(tmp_file_path)


def process_video(
    video_file,
    tracker,
    team_assigner,
    max_frames=300,
    skip_frames=2,
    resize_width=640,
    fast_mode=True,
):
    """Process a video using cached models and optimizations."""
    tmp_file_path = None
    try:
        # Save uploaded file to temp
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_file:
            tmp_file.write(video_file.read())
            tmp_file_path = tmp_file.name

        # Read frames with inline resizing
        video_frames = read_video(
            tmp_file_path,
            max_frames=max_frames if fast_mode else None,
            skip_frames=skip_frames if fast_mode else 1,
            resize_width=resize_width if fast_mode else None,
        )

        if not video_frames:
            raise ValueError("No frames could be read from the video file")

        print(f"Processing {len(video_frames)} frames...")

        # Get object tracks
        tracks = tracker.get_object_tracks(video_frames)

        if hasattr(tracker, "add_position_to_tracks"):
            tracker.add_position_to_tracks(tracks)

        # Reset team assigner state
        team_assigner.team_colors = {}
        team_assigner.player_team_dict = {}

        # Team assignment if players exist
        if "players" in tracks and tracks["players"] and tracks["players"][0]:
            team_assigner.assign_team_color(video_frames[0], tracks["players"][0])

            frame_step = 3 if fast_mode else 1

            for frame_num in range(0, len(tracks["players"]), frame_step):
                player_track = tracks["players"][frame_num]
                for player_id, track in player_track.items():
                    team = team_assigner.get_player_team(
                        video_frames[frame_num], track["bbox"], player_id
                    )
                    tracks["players"][frame_num][player_id]["team"] = team
                    tracks["players"][frame_num][player_id]["team_color"] = (
                        team_assigner.team_colors[team]
                    )

            # Fill skipped frames in fast mode
            if fast_mode and frame_step > 1:
                for frame_num, player_track in enumerate(tracks["players"]):
                    for player_id, track in player_track.items():
                        if (
                            "team" not in track
                            and player_id in team_assigner.player_team_dict
                        ):
                            team = team_assigner.player_team_dict[player_id]
                            tracks["players"][frame_num][player_id]["team"] = team
                            tracks["players"][frame_num][player_id]["team_color"] = (
                                team_assigner.team_colors[team]
                            )

        print("Basic processing completed, returning for post-processing...")
        # Don't draw annotations here - return raw data for post-processing
        return video_frames, tracks

    finally:
        if tmp_file_path and os.path.exists(tmp_file_path):
            os.unlink(tmp_file_path)
