"""Render inputs are provided separately and are always relative to the staging directory."""

import os
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np, subprocess as sp
from pathlib import Path
from functools import lru_cache

root = Path("roll")
typeface = Path(os.environ.get("MQ_FONTS", "fonts")) / "HarmonyOS_Sans_SC_Bold.ttf"
logo = Path("art/logo.mov")
