import zipfile
from pathlib import Path

import pytest
from mcp_actor import paths as actor_paths
from tools.read_image_file import read_image_file

PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
JPEG_BYTES = b"\xff\xd8\xff\xe0" + b"\x00" * 16
GIF87A_BYTES = b"GIF87a" + b"\x00" * 16
GIF89A_BYTES = b"GIF89a" + b"\x00" * 16
WEBP_BYTES = b"RIFF\x10\x00\x00\x00WEBP" + b"\x00" * 16


@pytest.fixture
def sandbox_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(actor_paths, "TARGET_AGENT_FILESYSTEM_ROOT", str(tmp_path))
    return tmp_path


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("filename", "payload", "expected_format"),
    [
        ("photo.png", JPEG_BYTES, "jpeg"),
        ("diagram.jpg", PNG_BYTES, "png"),
        ("anim.png", GIF87A_BYTES, "gif"),
        ("anim2.webp", GIF89A_BYTES, "gif"),
        ("banner.png", WEBP_BYTES, "webp"),
        ("real.png", PNG_BYTES, "png"),
        ("real.jpeg", JPEG_BYTES, "jpeg"),
        ("unknown.png", b"\x00\x01\x02\x03not-magic", "png"),
        ("unknown.jpg", b"\x00\x01\x02\x03not-magic", "jpeg"),
    ],
)
async def test_read_image_file_sniffs_format_from_content(
    sandbox_root: Path, filename: str, payload: bytes, expected_format: str
) -> None:
    (sandbox_root / filename).write_bytes(payload)

    result = await read_image_file(f"/{filename}")

    assert result.data == payload
    assert result._format == expected_format


@pytest.mark.asyncio
async def test_read_image_file_handles_simple_task_jpeg_fixtures_named_png(
    sandbox_root: Path,
) -> None:
    repo_root = Path(__file__).resolve().parents[5]
    snapshot_zip = repo_root / "examples" / "simple_task" / "original_snapshot.zip"
    if not snapshot_zip.is_file():
        pytest.skip("simple_task snapshot archive not present")

    with zipfile.ZipFile(snapshot_zip) as zf:
        png_members = [m for m in zf.namelist() if m.endswith(".png")]
        assert png_members
        for member in png_members:
            raw = zf.read(member)
            rel = member.removeprefix("filesystem/")
            dest = sandbox_root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)

            result = await read_image_file(f"/{rel}")
            assert result._format == "jpeg"


@pytest.mark.asyncio
async def test_read_image_file_rejects_unsupported_extension(
    sandbox_root: Path,
) -> None:
    (sandbox_root / "notes.txt").write_bytes(b"hello")
    with pytest.raises(ValueError, match="Unsupported image format"):
        await read_image_file("/notes.txt")
