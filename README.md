# Hand Gesture Game Hub

Play Rock-Paper-Scissors against the computer using **hand gestures from your webcam**. MediaPipe tracks the hand,
the program counts raised fingers to recognise your move, and a Flask web page shows the round and the result.

## How it works

1. A background thread reads webcam frames with **OpenCV** and passes them to **MediaPipe Hands**, which returns 21 landmarks for the hand.
2. Each finger is counted as raised when its tip sits above its middle joint (the thumb is checked sideways).
3. The finger count maps to a move: **0 → Rock**, **2 → Scissors**, **5 → Paper**. Anything else reads as unknown.
4. A move only counts once it has been held steady for several consecutive frames, which filters out flicker as the hand moves.
5. The **Flask** server exposes the current gesture at `/gesture`, and `/rps` plays a round against a random computer move.

A second window shows the camera feed with the hand skeleton and the detected gesture drawn on it.

## Tech stack

Python · Flask · OpenCV · MediaPipe · NumPy · HTML/CSS/JavaScript

## Getting started

Requires **Python 3.9–3.12** (the MediaPipe version this project uses has no build for 3.13 yet) and a webcam.

```bash
git clone https://github.com/Pranava-M/DSA-Hand-Gesture-Game-Hub.git
cd DSA-Hand-Gesture-Game-Hub
pip install -r requirements.txt
cd Rock_Paper_Sicssor
python zip_game.py
```

Open **http://localhost:5000**, show a gesture to the camera and press **Play Rock–Paper–Scissors**. Press **Q** in the camera window to
stop the tracker.

If no webcam is found, or it stops sending frames, the page shows **Camera not available** and the terminal
explains why.

> MediaPipe is pinned to 0.10.21 in `requirements.txt` because version 0.10.30 removed the `mp.solutions` API
> this project is built on.

## API

| Route | Returns |
| --- | --- |
| `GET /` | The game page |
| `GET /gesture` | The current stable gesture, e.g. `{"gesture": "Rock"}` |
| `GET /rps` | One round: your move, the computer's move and the result |

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

The tests need no webcam: they check finger counting on synthetic hand landmarks, every round's winner, the API
routes, and that a missing or frozen camera is reported instead of hanging. CI runs them on every pull request.

## Project structure

```text
Rock_Paper_Sicssor/
├── zip_game.py           Flask server, gesture-tracking thread and game logic
└── templates/
    └── index.html        Game page
requirements.txt
```

## Roadmap

More gesture-controlled games built around classic algorithms — such as a BFS path finder and a backtracking Sudoku
solver — are planned for the hub.

---

### Author

**Pranav Machireddy** — B.Tech Computer Science and Engineering, Amrita Vishwa Vidyapeetham  
[Portfolio](https://pranav-machireddy.netlify.app) · [LinkedIn](https://www.linkedin.com/in/pranav-machireddy-554163311) · [GitHub](https://github.com/Pranava-M)
