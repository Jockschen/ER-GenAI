import os
from datetime import datetime


def ensure_directories(root_path: str) -> None:
    directories = [
        os.path.join(root_path, "instance"),
        os.path.join(root_path, "static", "images"),
        os.path.join(root_path, "static", "results", "images"),
        os.path.join(root_path, "static", "results", "json"),
    ]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)


def generate_result_paths(root_path: str) -> tuple[str, str]:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    image_path = os.path.join(root_path, "static", "results", "images", f"er_{timestamp}.png")
    json_path = os.path.join(root_path, "static", "results", "json", f"er_{timestamp}.json")
    return image_path, json_path
