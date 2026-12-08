import base64
from io import BytesIO

import pytest
from PIL import Image

from runner.utils.image_fetch import (
    normalize_mcp_image,
    normalize_mcp_image_for_anthropic,
)


def _encode_image(fmt: str, size: tuple[int, int] = (32, 32)) -> str:
    buf = BytesIO()
    Image.new("RGB", size, color=(20, 120, 200)).save(buf, format=fmt)
    return base64.b64encode(buf.getvalue()).decode("ascii")


@pytest.mark.parametrize(
    ("pil_fmt", "claimed_mime", "expected_mime"),
    [
        ("JPEG", "image/png", "image/jpeg"),
        ("PNG", "image/jpeg", "image/png"),
        ("GIF", "image/png", "image/gif"),
        ("WEBP", "image/png", "image/webp"),
    ],
)
def test_normalize_mcp_image_for_anthropic_corrects_mismatched_mime(
    pil_fmt: str, claimed_mime: str, expected_mime: str
) -> None:
    data_b64 = _encode_image(pil_fmt)
    out_b64, out_mime = normalize_mcp_image_for_anthropic(
        data_b64, claimed_mime, downscale=False
    )
    assert out_b64 == data_b64
    assert out_mime == expected_mime


def test_normalize_mcp_image_fast_path_corrects_mismatched_mime() -> None:
    data_b64 = _encode_image("JPEG")
    out_b64, out_mime = normalize_mcp_image(
        data_b64, "image/png", max_b64_bytes=5_000_000, max_dim=None
    )
    assert out_b64 == data_b64
    assert out_mime == "image/jpeg"


def test_normalize_mcp_image_preserves_mime_for_unrecognized_bytes() -> None:
    data_b64 = base64.b64encode(b"not-a-known-image-header").decode("ascii")
    out_b64, out_mime = normalize_mcp_image(
        data_b64, "image/png", max_b64_bytes=5_000_000, max_dim=None
    )
    assert out_b64 == data_b64
    assert out_mime == "image/png"
