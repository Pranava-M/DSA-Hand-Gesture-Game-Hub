"""Tests for the gesture game that need no webcam."""
import itertools
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Rock_Paper_Sicssor"))
import zip_game  # noqa: E402  (importing must not open the camera)


def hand(raised):
    """21 MediaPipe-style landmarks with the given fingers raised (thumb, index, middle, ring, pinky)."""
    pts = [SimpleNamespace(x=0.5, y=0.5) for _ in range(21)]
    # Thumb: tip (4) left of the joint (3) when extended
    pts[3].x, pts[4].x = 0.5, (0.4 if raised[0] else 0.6)
    # Other fingers: tip above (smaller y) the middle joint two points below it when raised
    for finger, tip in enumerate([8, 12, 16, 20], start=1):
        pts[tip - 2].y = 0.5
        pts[tip].y = 0.3 if raised[finger] else 0.7
    return SimpleNamespace(landmark=pts)


@pytest.mark.parametrize("raised, move", [
    ((0, 0, 0, 0, 0), "Rock"),
    ((0, 1, 1, 0, 0), "Scissors"),
    ((1, 1, 1, 1, 1), "Paper"),
    ((0, 1, 0, 0, 0), "Unknown"),
])
def test_finger_count_maps_to_a_move(raised, move):
    assert zip_game.count_fingers(hand(raised)) == sum(raised)
    assert zip_game.gesture_from_count(sum(raised)) == move


def test_every_round_has_the_right_winner():
    wins = {("Rock", "Scissors"), ("Paper", "Rock"), ("Scissors", "Paper")}
    for user, comp in itertools.product(zip_game.GESTURES, repeat=2):
        expected = "Draw!" if user == comp else "You Win!" if (user, comp) in wins else "Computer Wins!"
        assert zip_game.decide(user, comp) == expected
    assert zip_game.decide("Unknown", "Rock") == "Waiting for valid gesture..."


def test_routes(monkeypatch):
    client = zip_game.app.test_client()
    assert client.get("/").status_code == 200
    monkeypatch.setitem(zip_game.gesture_data, "gesture", "Rock")
    monkeypatch.setattr(zip_game.random, "choice", lambda options: "Scissors")
    assert client.get("/gesture").get_json() == {"gesture": "Rock"}
    assert client.get("/rps").get_json() == {"you": "Rock", "computer": "Scissors", "result": "You Win!"}


class DeadCamera:
    """A camera that opens but never delivers a frame."""
    def __init__(self, opened=True):
        self.opened = opened
        self.reads = 0
    def isOpened(self):
        return self.opened
    def read(self):
        self.reads += 1
        return False, None
    def release(self):
        pass


@pytest.mark.parametrize("opened", [False, True])
def test_missing_or_dead_camera_is_reported_and_the_loop_stops(monkeypatch, opened):
    camera = DeadCamera(opened)
    monkeypatch.setattr(zip_game.cv2, "VideoCapture", lambda index: camera)
    monkeypatch.setattr(zip_game.time, "sleep", lambda s: None)
    monkeypatch.setattr(zip_game.cv2, "destroyAllWindows", lambda: None)
    monkeypatch.setitem(zip_game.gesture_data, "gesture", "None")
    zip_game.gesture_loop()          # returns instead of spinning forever
    assert zip_game.gesture_data["gesture"] == zip_game.CAMERA_UNAVAILABLE
    assert camera.reads <= zip_game.MAX_FAILED_READS
