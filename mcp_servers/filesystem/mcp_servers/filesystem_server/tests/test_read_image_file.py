"""Tests for read_image_file's media type detection (issue #205).

The media type sent to the model must match the image bytes. Anthropic rejects
a JPEG declared as image/png, and the simple_task fixtures are JPEGs named .png.
"""

import io
import zipfile
from pathlib import Path

import mcp_actor.paths
import pytest
from PIL import Image as PILImage
from tools.read_image_file import detect_image_format, read_image_file

SIMPLE_TASK_SNAPSHOT = (
    Path(__file__).resolve().parents[5]
    / "examples"
    / "simple_task"
    / "original_snapshot.zip"
)


def _encode(fmt: str) -> bytes:
    buf = io.BytesIO()
    PILImage.new("RGB", (4, 4), (200, 30, 30)).save(buf, format=fmt)
    return buf.getvalue()


@pytest.fixture
def fs_root(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp_actor.paths, "TARGET_AGENT_FILESYSTEM_ROOT", str(tmp_path))
    return tmp_path


async def _read(fs_root: Path, name: str, data: bytes):
    (fs_root / name).write_bytes(data)
    return await read_image_file(f"/{name}")


@pytest.mark.parametrize(
    ("pil_format", "expected"),
    [("PNG", "png"), ("JPEG", "jpeg"), ("GIF", "gif"), ("WEBP", "webp")],
)
def test_detect_image_format_recognizes_supported_formats(pil_format, expected):
    assert detect_image_format(_encode(pil_format)) == expected


@pytest.mark.parametrize(
    "data",
    [b"", b"\x89PN", b"<html>404</html>", b"RIFF\x00\x00\x00\x00WAVE", b"BM\x00\x00"],
)
def test_detect_image_format_returns_none_for_other_bytes(data):
    assert detect_image_format(data) is None


@pytest.mark.parametrize(
    ("name", "pil_format", "mime"),
    [
        ("photo.png", "PNG", "image/png"),
        ("photo.jpg", "JPEG", "image/jpeg"),
        ("photo.JPEG", "JPEG", "image/jpeg"),
        ("anim.gif", "GIF", "image/gif"),
        ("pic.webp", "WEBP", "image/webp"),
    ],
)
@pytest.mark.asyncio
async def test_correctly_named_images_keep_their_type(fs_root, name, pil_format, mime):
    image = await _read(fs_root, name, _encode(pil_format))
    assert image.to_image_content().mimeType == mime


@pytest.mark.parametrize(
    ("name", "pil_format", "mime"),
    [
        ("really_a_jpeg.png", "JPEG", "image/jpeg"),
        ("really_a_png.jpg", "PNG", "image/png"),
        ("really_a_webp.gif", "WEBP", "image/webp"),
    ],
)
@pytest.mark.asyncio
async def test_media_type_follows_content_not_extension(
    fs_root, name, pil_format, mime
):
    image = await _read(fs_root, name, _encode(pil_format))
    assert image.to_image_content().mimeType == mime


@pytest.mark.parametrize("data", [b"", b"<html>Not Found</html>", b"\x89PN"])
@pytest.mark.asyncio
async def test_non_image_content_is_rejected_with_a_clear_error(fs_root, data):
    with pytest.raises(ValueError, match="not a supported image"):
        await _read(fs_root, "broken.png", data)


@pytest.mark.asyncio
async def test_unsupported_extension_still_rejected(fs_root):
    with pytest.raises(ValueError, match="Unsupported image format"):
        await _read(fs_root, "scan.bmp", _encode("PNG"))


@pytest.mark.skipif(
    not SIMPLE_TASK_SNAPSHOT.exists(), reason="example snapshot missing"
)
@pytest.mark.asyncio
async def test_simple_task_fixtures_are_sent_as_jpeg(fs_root):
    """The shipped fixtures that triggered #205: JPEG bytes under .png names."""
    with zipfile.ZipFile(SIMPLE_TASK_SNAPSHOT) as snapshot:
        names = [n for n in snapshot.namelist() if n.lower().endswith(".png")]
        assert names
        for i, name in enumerate(names):
            image = await _read(fs_root, f"fixture_{i}.png", snapshot.read(name))
            assert image.to_image_content().mimeType == "image/jpeg", name
