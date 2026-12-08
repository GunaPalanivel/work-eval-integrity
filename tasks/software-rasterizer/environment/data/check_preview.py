#!/usr/bin/env python3
"""Smoke check: render preview cameras (frames 0 and 2) with the provided rasterizer."""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image

PREVIEW_FRAMES = (0, 2)
MIN_NONBLACK_PIXELS = 500
MAX_NONBLACK_PIXELS = 512 * 512


def load_rasterizer():
    path = "/app/data/rasterizer.py"
    spec = importlib.util.spec_from_file_location("rasterizer", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    rasterizer = load_rasterizer()
    vertices, uvs, faces = rasterizer.load_obj("/app/data/satellite.obj")
    texture_np = np.array(Image.open("/app/data/satellite_tex.png"), dtype=np.float64)

    with open("/app/data/scene.json") as f:
        scene = json.load(f)

    width = scene["viewport"]["width"]
    height = scene["viewport"]["height"]
    rendering = scene["rendering"]

    for idx in PREVIEW_FRAMES:
        frame_config = scene["frames"][idx]
        img_data = rasterizer.render_frame(
            vertices, uvs, faces, frame_config, texture_np, rendering,
            rasterizer.load_render_spec("/app/data/render_spec.json"), width, height
        )
        out_path = f"/app/frame_{idx}.png"
        Image.fromarray(img_data).save(out_path)

        if not os.path.exists(out_path):
            print(f"FAIL: {out_path} not written", file=sys.stderr)
            sys.exit(1)

        arr = np.array(Image.open(out_path))
        if arr.shape != (height, width, 3):
            print(f"FAIL: {out_path} has wrong shape {arr.shape}", file=sys.stderr)
            sys.exit(1)

        nonblack = int(np.sum(np.any(arr > 0, axis=2)))
        if nonblack < MIN_NONBLACK_PIXELS or nonblack > MAX_NONBLACK_PIXELS:
            print(
                f"FAIL: {out_path} non-black pixel count {nonblack} outside plausible range",
                file=sys.stderr,
            )
            sys.exit(1)

    print("OK: preview cameras rendered")


if __name__ == "__main__":
    main()
