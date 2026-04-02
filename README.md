# 🎹 Day 07 — KeyboardOscilloscope

Every keypress generates a sine wave. Multiple keys = a chord. Watch the waves combine live on screen — exactly like a real oscilloscope.

---

## What it does

| Action | Result |
|---|---|
| Press a key | Plays a sine wave tone |
| Hold multiple keys | Plays a chord (superposition) |
| Release a key | Tone stops |
| ESC / close window | Quit |

---

## Keyboard layout

```
1  2  3  4  5          → C7  D7  E7  F7  G7  (very high)
Q  W  E  R  T  Y  U   → C6  D6  E6  F6  G6  A6  B6  (high)
A  S  D  F  G  H  J   → C5  D5  E5  F5  G5  A5  B5  (mid)
Z  X  C  V  B  N  M   → C4  D4  E4  F4  G4  A4  B4  (low)
```

---

## Setup (run once)

```bash
bash setup.sh
```

## Run

```bash
source venv/bin/activate
python day07_keyboard_oscilloscope.py
```

---

## Mac fix: keys not working

```
System Settings → Privacy & Security → Accessibility → ✅ Terminal
```

---

## The physics: what is superposition?

When two sine waves exist at the same time, they simply **add together**:

```
signal = sin(2π × 261 × t)   ← C4
       + sin(2π × 329 × t)   ← E4
       + sin(2π × 392 × t)   ← G4
```

The combined signal is what your speaker cone physically moves. Where peaks align → louder (**constructive interference**). Where a peak meets a trough → quieter (**destructive interference**). The white line on screen is exactly that combined signal.

This is the same principle behind FM radio, analog synthesizers, PWM signals, and DACs.

---

## Common fixes

| Problem | Fix |
|---|---|
| Audio clicks/pops | `BUFFER_SIZE` in code → increase to `2048` |
| Keys not detected | See Mac Accessibility fix above |
| Window laggy | Already using pygame (fastest option) |
| mediapipe install fails | `pip install mediapipe==0.10.33 --no-cache-dir` |

---

## Tech stack

- **numpy** — sine wave math
- **sounddevice** — audio output to speakers
- **pygame** — window, keyboard events, real-time drawing
- **mediapipe 0.10.33** — course dependency