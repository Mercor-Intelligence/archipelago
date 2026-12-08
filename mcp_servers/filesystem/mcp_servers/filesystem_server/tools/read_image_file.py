import os
from typing import Annotated

from fastmcp.utilities.types import Image
from loguru import logger
from pydantic import Field
from utils.decorators import make_async_background
from utils.path_utils import (
    PathTraversalError,
)
from utils.path_utils import (
    resolve_under_root as _resolve_under_root,
)
from utils.path_utils import (
    validate_real_path as _validate_real_path,
)

_EXTENSION_TO_FORMAT = {
    "png": "png",
    "jpg": "jpeg",
    "jpeg": "jpeg",
    "gif": "gif",
    "webp": "webp",
}


def detect_image_format(data: bytes) -> str | None:
    """Identify a supported image format from its leading magic bytes.

    Returns 'png', 'jpeg', 'gif' or 'webp', or None if the bytes do not start
    with the signature of any of them.

    The media type sent to the model provider must describe the bytes, not
    the filename: Anthropic rejects a request whose declared media type does
    not match the image data, so a JPEG saved as ``photo.png`` fails the
    whole turn (Gemini happens to tolerate it, which hides the problem).
    """
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "gif"
    # WEBP is a RIFF container: "RIFF" <4-byte size> "WEBP".
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


@make_async_background
def read_image_file(
    file_path: Annotated[
        str,
        Field(
            description="Absolute path to the image file within the sandbox filesystem. REQUIRED. Must start with '/'. Supported formats: PNG, JPG, JPEG, GIF, WEBP (case-insensitive). Example: '/images/screenshot.png' or '/uploads/photo.jpg'. Returns an Image object with 'data' (binary image content) and 'format' (string: 'png', 'jpeg', 'gif', or 'webp'). The format is detected from the file content, so a JPEG saved with a .png name is returned as 'jpeg'. Raises FileNotFoundError if file doesn't exist, ValueError for unsupported formats, content that is not a supported image, or non-file paths, RuntimeError for read failures."
        ),
    ],
) -> Image:
    """Read an image file and return it for vision APIs. Use to pass images to vision-capable agents."""
    if not isinstance(file_path, str) or not file_path:
        raise ValueError("File path is required and must be a string")

    if not file_path.startswith("/"):
        raise ValueError("File path must start with /")

    # Validate file extension
    file_ext = file_path.lower().split(".")[-1]
    if file_ext not in _EXTENSION_TO_FORMAT:
        raise ValueError(
            f"Unsupported image format: {file_ext}. Supported formats: png, jpg, jpeg, gif, webp"
        )

    try:
        target_path = _resolve_under_root(file_path)
    except PathTraversalError as exc:
        raise ValueError(f"Access denied: {file_path}") from exc

    # SECURITY: Use lstat to check existence without following symlinks
    if not os.path.lexists(target_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # SECURITY: Validate real path is within sandbox before any file operations
    real_path = _validate_real_path(target_path)

    if not os.path.isfile(real_path):
        raise ValueError(f"Not a file: {file_path}")

    try:
        with open(real_path, "rb") as f:
            image_data = f.read()
    except Exception as exc:
        raise RuntimeError(f"Failed to read image file: {repr(exc)}") from exc

    # The format comes from the bytes; the extension is only a hint.
    image_format = detect_image_format(image_data)
    if image_format is None:
        # Not a PNG/JPEG/GIF/WEBP whatever the name says (empty, truncated,
        # an HTML error page saved as .png, ...). No vision API can decode it,
        # and sending it anyway fails the provider call, which the agent can
        # only retry until it gives up. Raising here lets it move on.
        raise ValueError(
            f"File content is not a supported image (PNG, JPEG, GIF or WEBP): "
            f"{file_path}"
        )

    expected_format = _EXTENSION_TO_FORMAT[file_ext]
    if image_format != expected_format:
        logger.warning(
            f"read_image_file: {file_path} has a .{file_ext} extension but "
            f"contains {image_format.upper()} data; sending it as image/{image_format}"
        )

    return Image(data=image_data, format=image_format)
