#!/bin/bash
# ============================================================
# SETUP SCRIPT — Day 07 KeyboardOscilloscope
# Run this ONCE to set up your virtual environment.
# Usage: bash setup.sh
# ============================================================

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║  Day 07 Setup — KeyboardOscilloscope         ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

# ---- STEP 1: Create a virtual environment ----
# A venv is an isolated Python sandbox.
# Packages you install inside it don't affect the rest of your Mac.
echo "➤  Creating virtual environment at ./venv ..."
python3 -m venv venv

# ---- STEP 2: Activate the venv ----
# "source" runs the activate script inside our current shell,
# so every python/pip command now points into ./venv/
echo "➤  Activating virtual environment ..."
source venv/bin/activate

# ---- STEP 3: Upgrade pip ----
# pip is the package installer. Old versions sometimes have bugs.
echo "➤  Upgrading pip ..."
pip install --upgrade pip --quiet

# ---- STEP 4: Install project dependencies ----
echo ""
echo "➤  Installing packages (this may take 1-2 min) ..."
echo ""

# numpy: fast array math — we use it to generate sine waves
pip install numpy

# sounddevice: sends audio data to your Mac's speakers
pip install sounddevice

# pygame: window + keyboard event detection + drawing
pip install pygame

# mediapipe 0.10.33 — required by the course (used in other days)
# M4 Mac: pip automatically picks the arm64 wheel
pip install mediapipe==0.10.33

echo ""
echo "✅  All packages installed!"
echo ""

# ---- STEP 5: Verify installs ----
echo "➤  Verifying installs ..."
python3 -c "import numpy; print(f'   numpy       {numpy.__version__}')"
python3 -c "import sounddevice; print(f'   sounddevice {sounddevice.__version__}')"
python3 -c "import pygame; print(f'   pygame      {pygame.__version__}')"
python3 -c "import mediapipe; print(f'   mediapipe   {mediapipe.__version__}')" 2>/dev/null \
  || echo "   mediapipe   (check manually — some M4 builds need a moment)"

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║  Setup complete! To run the project:         ║"
echo "║                                              ║"
echo "║    source venv/bin/activate                  ║"
echo "║    python day07_keyboard_oscilloscope.py     ║"
echo "║                                              ║"
echo "║  Mac tip: if keys don't work →               ║"
echo "║  System Settings → Privacy → Accessibility   ║"
echo "║  → enable your Terminal app                  ║"
echo "╚══════════════════════════════════════════════╝"
echo ""