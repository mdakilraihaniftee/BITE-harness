"""Record paired PI DA3 route evidence using a pinned source or wheel overlay."""

import argparse
import asyncio
import base64
import hashlib
import io
import json
import random
import sys
from importlib.abc import MetaPathFinder
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from fastapi import UploadFile
from PIL import Image


class HideOptionalPackages(MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split(".")[0] in {"open3d", "pycolmap"}:
            raise ModuleNotFoundError(f"PI comparison hides {fullname}", name=fullname)


async def measure(paths, *, seeded):
    from openvlharness.services.tools.depth_estimation import server

    if server.DEVICE != "cuda" or torch.cuda.device_count() != 1:
        raise RuntimeError("Select one idle PI GPU for the comparison")

    def upload(path):
        return UploadFile(io.BytesIO(path.read_bytes()), filename=path.name)

    preprocessing = []
    autocast_dtypes = []
    preprocess = server.MODEL._preprocess_inputs
    autocast = torch.autocast

    def record_preprocessing(images, extrinsics, intrinsics, process_res, process_res_method):
        result = preprocess(images, extrinsics, intrinsics, process_res, process_res_method)
        preprocessing.append({
            "input_sizes": [list(image.size) for image in images],
            "process_res": process_res,
            "method": process_res_method,
            "processed_shape": list(result[0].shape),
        })
        return result

    def record_autocast(*args, **kwargs):
        autocast_dtypes.append(str(kwargs.get("dtype")))
        return autocast(*args, **kwargs)

    torch.cuda.reset_peak_memory_stats()
    if seeded:
        random.seed(42)
        np.random.seed(42)
        torch.manual_seed(42)
    with (
        patch.object(server.MODEL, "_preprocess_inputs", side_effect=record_preprocessing),
        patch.object(torch, "autocast", side_effect=record_autocast),
    ):
        depth = await server.depth(upload(paths[0]), colormap="inferno")
        poses = await server.pose([upload(path) for path in paths[1:]])
    png = base64.b64decode(depth["depth_map_base64"])
    arrays = {
        "metric_depth": np.frombuffer(
            base64.b64decode(depth["depth_meters_b64"]), dtype=np.float32,
        ).reshape(depth["depth_shape"]),
        "depth_intrinsics": np.asarray(depth["intrinsics"]),
        "depth_extrinsics": np.asarray(depth["extrinsics"]),
        "pose_intrinsics": np.asarray(poses["intrinsics"]),
        "pose_extrinsics": np.asarray(poses["extrinsics"]),
    }
    receipt = {
        "seed": 42 if seeded else None,
        "model": depth["model_id"],
        "gpu": torch.cuda.get_device_name(),
        "torch": str(torch.__version__),
        "cuda": torch.version.cuda,
        "input_sha256": [hashlib.sha256(path.read_bytes()).hexdigest() for path in paths],
        "preprocessing": preprocessing,
        "autocast_dtypes": autocast_dtypes,
        "weight_dtype": str(next(server.MODEL.parameters()).dtype),
        "image_sizes": poses["image_sizes"],
        "depth_shape": depth["depth_shape"],
        "png_size": Image.open(io.BytesIO(png)).size,
        "png_sha256": hashlib.sha256(png).hexdigest(),
        "peak_allocated_bytes": torch.cuda.max_memory_allocated(),
        "peak_reserved_bytes": torch.cuda.max_memory_reserved(),
    }
    return arrays, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("depth_image", type=Path)
    parser.add_argument("pose_images", type=Path, nargs=2)
    parser.add_argument("--hide-optional", action="store_true")
    parser.add_argument("--unseeded", action="store_true")
    args = parser.parse_args()
    if args.hide_optional:
        sys.meta_path.insert(0, HideOptionalPackages())
    arrays, receipt = asyncio.run(
        measure([args.depth_image, *args.pose_images], seeded=not args.unseeded),
    )
    if args.hide_optional and {"open3d", "pycolmap"} & sys.modules.keys():
        raise RuntimeError("An optional dependency leaked into the patched process")
    np.savez(args.output.with_suffix(".npz"), **arrays)
    args.output.with_suffix(".json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
