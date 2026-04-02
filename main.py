"""
BUILDCORED ORCAS — Day 07: KeyboardOscilloscope
================================================
Same project, but uses matplotlib for display instead of pygame.
This fixes the Python 3.14 + Apple Silicon compatibility issue.

CONTROLS:
- Press keys Z-M (low), A-J (mid), Q-U (high)
- Hold multiple keys = chord
- Press ESC or close the window to quit

IMPORTANT: Click the plot window once to make sure it captures keypresses.
"""

import os
import numpy as np
import sounddevice as sd
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import FancyBboxPatch
import threading
import sys

# ============================================================
# AUDIO SETTINGS
# ============================================================
SAMPLE_RATE = 44100   # 44100 samples/sec = CD quality
BUFFER_SIZE = 1024    # samples per audio callback
AMPLITUDE   = 0.15    # volume per tone (low to avoid clipping with chords)

# ============================================================
# SHARED STATE
# ============================================================
active_frequencies = set()   # which frequencies are currently playing
lock = threading.Lock()      # prevents audio + display threads colliding

# ============================================================
# AUDIO CALLBACK
# ============================================================
def audio_callback(outdata, frames, time_info, status):
    """
    Called ~43x/sec by sounddevice to fill the speaker buffer.
    Generates a sine wave for each active frequency, adds them together
    (superposition), and sends the result to the speakers.
    """
    t = np.arange(frames) / SAMPLE_RATE

    if not hasattr(audio_callback, 'phase'):
        audio_callback.phase = 0.0

    signal = np.zeros(frames, dtype=np.float32)

    with lock:
        freqs = list(active_frequencies)

    for freq in freqs:
        # Sine wave formula: A * sin(2π * f * t + phase)
        signal += AMPLITUDE * np.sin(2 * np.pi * freq * t + audio_callback.phase)

    # Clip to prevent distortion when many keys are held
    signal = np.clip(signal, -0.8, 0.8)

    # Advance phase so wave is continuous between buffers (no clicks)
    audio_callback.phase += 2 * np.pi * frames / SAMPLE_RATE

    outdata[:, 0] = signal

# ============================================================
# START AUDIO
# ============================================================
try:
    audio_stream = sd.OutputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BUFFER_SIZE,
        channels=1,
        dtype='float32',
        callback=audio_callback,
    )
    audio_stream.start()
    print("✅ Audio stream started")
except Exception as e:
    print(f"❌ Audio failed: {e}")
    sys.exit(1)

# ============================================================
# KEY → FREQUENCY MAPPING
# ============================================================
# Maps keyboard characters to musical note frequencies (Hz).
# Each octave doubles the frequency: C4=261, C5=523, C6=1047

KEY_TO_FREQ = {
    # Bottom row — C4 to B4 (low octave)
    'z': 261.63, 'x': 293.66, 'c': 329.63, 'v': 349.23,
    'b': 392.00, 'n': 440.00, 'm': 493.88,

    # Middle row — C5 to B5
    'a': 523.25, 's': 587.33, 'd': 659.25, 'f': 698.46,
    'g': 783.99, 'h': 880.00, 'j': 987.77,

    # Top row — C6 to B6 (high octave, added)
    'q': 1046.50, 'w': 1174.66, 'e': 1318.51, 'r': 1396.91,
    't': 1567.98, 'y': 1760.00, 'u': 1975.53,

    # Number row — C7 to G7 (very high)
    '1': 2093.00, '2': 2349.32, '3': 2637.02,
    '4': 2793.83, '5': 3135.96,
}

FREQ_TO_NOTE = {
    261.63:"C4", 293.66:"D4", 329.63:"E4", 349.23:"F4",
    392.00:"G4", 440.00:"A4", 493.88:"B4",
    523.25:"C5", 587.33:"D5", 659.25:"E5", 698.46:"F5",
    783.99:"G5", 880.00:"A5", 987.77:"B5",
    1046.50:"C6",1174.66:"D6",1318.51:"E6",1396.91:"F6",
    1567.98:"G6",1760.00:"A6",1975.53:"B6",
    2093.00:"C7",2349.32:"D7",2637.02:"E7",
    2793.83:"F7",3135.96:"G7",
}

# Colors for each wave
WAVE_COLORS = [
    '#4FC3F7', '#81C784', '#FFB74D', '#F06292',
    '#BA68C8', '#FFF176', '#80DEEA', '#FF8A65',
    '#AED581', '#9575CD', '#FFD54F', '#64B5F6',
]

# ============================================================
# MATPLOTLIB SETUP
# ============================================================
plt.style.use('dark_background')   # Dark theme — looks like a real oscilloscope

fig, ax = plt.subplots(figsize=(12, 6))
fig.patch.set_facecolor('#0A0A12')  # Near-black background
ax.set_facecolor('#0A0A12')

# Axis styling
ax.set_xlim(0, 1)
ax.set_ylim(-1.2, 1.2)
ax.set_xlabel("Time →", color='#B4B4C8', fontsize=10)
ax.set_ylabel("Amplitude", color='#B4B4C8', fontsize=10)
ax.tick_params(colors='#555570')
for spine in ax.spines.values():
    spine.set_color('#1E1E2D')

# Horizontal grid lines at ±0.25, ±0.5, ±0.75, ±1.0
for y in [-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1]:
    lw = 0.8 if y != 0 else 1.5
    col = '#1E1E2D' if y != 0 else '#323248'
    ax.axhline(y=y, color=col, linewidth=lw, zorder=0)

# Title
title_text = ax.set_title("KeyboardOscilloscope — Day 07",
                           color='#B4B4C8', fontsize=14, pad=12)

# Status text (top left)
status_text = ax.text(0.01, 1.08, "No tones — press a key",
                      transform=ax.transAxes,
                      color='#505068', fontsize=10, va='top')

# Legend text (top right)
legend_text = ax.text(0.99, 1.08, "",
                      transform=ax.transAxes,
                      color='white', fontsize=9, va='top', ha='right',
                      family='monospace')

# Pre-create line objects for individual waves (max 14) + 1 sum line
# We'll show/hide them as needed
MAX_WAVES = 14
wave_lines = [ax.plot([], [], lw=1, alpha=0.8, color=WAVE_COLORS[i % len(WAVE_COLORS)])[0]
              for i in range(MAX_WAVES)]
sum_line,  = ax.plot([], [], lw=2.5, color='white', label='SUM', zorder=10)

NUM_POINTS = 900   # number of x-points to draw across the screen
x_vals     = np.linspace(0, 1, NUM_POINTS)  # x-axis values (just for display)

# ============================================================
# KEY EVENT HANDLERS — matplotlib version
# ============================================================
def on_key_press(event):
    """Called by matplotlib when a key is pressed."""
    key = event.key  # e.g. 'z', 'a', '1'

    if key == 'escape':
        cleanup_and_exit()
        return

    if key in KEY_TO_FREQ:
        freq = KEY_TO_FREQ[key]
        with lock:
            active_frequencies.add(freq)
        note = FREQ_TO_NOTE.get(freq, f"{freq:.0f}")
        print(f"  ♪ Press   {note:4s}  ({freq:7.2f} Hz)")

def on_key_release(event):
    """Called by matplotlib when a key is released."""
    key = event.key
    if key in KEY_TO_FREQ:
        freq = KEY_TO_FREQ[key]
        with lock:
            active_frequencies.discard(freq)
        note = FREQ_TO_NOTE.get(freq, f"{freq:.0f}")
        print(f"  ✕ Release {note:4s}  ({freq:7.2f} Hz)")

fig.canvas.mpl_connect('key_press_event',   on_key_press)
fig.canvas.mpl_connect('key_release_event', on_key_release)

# ============================================================
# ANIMATION UPDATE — called ~30x/second to redraw the waves
# ============================================================
def update(frame):
    """
    This function runs every ~33ms to redraw the oscilloscope.
    It reads active_frequencies, generates sine waves, draws them,
    and draws their sum (superposition) as the thick white line.
    """
    with lock:
        freqs = sorted(active_frequencies)  # sorted = consistent color assignment

    # Hide all wave lines first
    for line in wave_lines:
        line.set_data([], [])

    sum_wave = np.zeros(NUM_POINTS)  # accumulator for superposition

    if not freqs:
        sum_line.set_data([], [])
        status_text.set_text("No tones — press a key")
        status_text.set_color('#505068')
        legend_text.set_text("")
        return wave_lines + [sum_line, status_text, legend_text]

    # Generate and draw each individual wave
    scale = 0.35  # how tall each individual wave appears (fraction of y-axis)
    legend_lines = []

    for i, freq in enumerate(freqs):
        # Generate display wave: 3 full cycles shown across the x-axis
        t    = np.linspace(0, 3 / freq, NUM_POINTS)
        wave = np.sin(2 * np.pi * freq * t) * scale

        # Add to superposition total
        sum_wave += np.sin(2 * np.pi * freq * t)

        # Draw the individual wave
        if i < MAX_WAVES:
            wave_lines[i].set_data(x_vals, wave)
            wave_lines[i].set_color(WAVE_COLORS[i % len(WAVE_COLORS)])

        note = FREQ_TO_NOTE.get(freq, f"{freq:.0f}Hz")
        legend_lines.append(f"{note} ({freq:.0f}Hz)")

    # Normalize sum so it always fits on screen regardless of how many keys
    max_val      = max(abs(sum_wave.max()), abs(sum_wave.min()), 1)
    sum_norm     = (sum_wave / max_val) * 0.9  # 90% of screen height
    sum_line.set_data(x_vals, sum_norm)

    # Update status and legend text
    n = len(freqs)
    status_text.set_text(f"{n} active tone{'s' if n!=1 else ''}")
    status_text.set_color('#4FC3F7')
    legend_text.set_text("  |  ".join(legend_lines) + f"\n  WHITE = superposition of {n} wave{'s' if n!=1 else ''}")

    return wave_lines + [sum_line, status_text, legend_text]

# ============================================================
# CLEANUP
# ============================================================
def cleanup_and_exit():
    audio_stream.stop()
    audio_stream.close()
    plt.close('all')
    print("\n✅ KeyboardOscilloscope ended.")
    print("🎉 Week 1 complete!")
    sys.exit(0)

def on_close(event):
    cleanup_and_exit()

fig.canvas.mpl_connect('close_event', on_close)

# ============================================================
# LAUNCH
# ============================================================
print("\n╔══════════════════════════════════════╗")
print("║  KeyboardOscilloscope — Day 07       ║")
print("╠══════════════════════════════════════╣")
print("║  Low   row: Z X C V B N M  (C4–B4)  ║")
print("║  Mid   row: A S D F G H J  (C5–B5)  ║")
print("║  High  row: Q W E R T Y U  (C6–B6)  ║")
print("║  V.High   : 1 2 3 4 5      (C7–G7)  ║")
print("║  Hold multiple keys = chord          ║")
print("║  Click the window first!             ║")
print("╚══════════════════════════════════════╝\n")

# Start the animation — interval=33ms ≈ 30fps
ani = animation.FuncAnimation(fig, update, interval=33, blit=True, cache_frame_data=False)

plt.tight_layout()
plt.show()  # This opens the window and blocks until closed