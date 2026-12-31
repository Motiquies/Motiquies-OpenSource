"""Common scene size and local footage for Seaside 2026."""

from film_paths import *
from PIL import ImageFilter, ImageEnhance
import sys, math

W, H = 1920, 1080
FPS = 60
font = str(typeface)
files = {f.stem: f for f in root.glob("*.mp4")}
