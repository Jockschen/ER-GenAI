import os
import tempfile
from datetime import datetime


IS_VERCEL = bool(os.getenv("VERCEL"))


def _runtime_root(root_path: str) -> str:
    return tempfile.gettempdir() if IS_VERCEL else root_path


def ensure_directories(root_path: str) -> None:
    runtime_root = _runtime_root(root_path)
    directories = [
        os.path.join(runtime_root, "instance"),
        os.path.join(runtime_root, "static", "results", "images"),
        os.path.join(runtime_root, "static", "results", "json"),
    ]
    if not IS_VERCEL:
        directories.append(os.path.join(root_path, "static", "images"))

    for directory in directories:
        os.makedirs(directory, exist_ok=True)


def generate_result_paths(root_path: str) -> tuple[str, str]:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    runtime_root = _runtime_root(root_path)
    image_path = os.path.join(runtime_root, "static", "results", "images", f"er_{timestamp}.png")
    json_path = os.path.join(runtime_root, "static", "results", "json", f"er_{timestamp}.json")
    return image_path, json_path
