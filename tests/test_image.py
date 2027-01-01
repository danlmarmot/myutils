import subprocess
from datetime import datetime
from unittest.mock import patch

import pytest

from myutils.image import (
    EXIFTOOL,
    exif_set_datetime,
    image_get_capture_one_color_labels,
)


def test_exif_set_datetime_raises_timeout_and_removes_temp_file(tmp_path):
    image = tmp_path / "a.webp"
    leftover = tmp_path / "a.webp_exiftool_tmp"
    leftover.touch()
    with patch("myutils.image.subprocess.run", side_effect=subprocess.TimeoutExpired("exiftool", 2)):
        with pytest.raises(subprocess.TimeoutExpired):
            exif_set_datetime(image, datetime(2025, 1, 1))
    assert not leftover.exists()


def test_exif_set_datetime_returns_false_on_other_errors(tmp_path):
    with patch("myutils.image.subprocess.run", side_effect=OSError("boom")):
        assert exif_set_datetime(tmp_path / "a.webp", datetime(2025, 1, 1)) is False


def test_color_labels_are_read_in_batches(tmp_path):
    files = [tmp_path / f"é {i}.gif" for i in range(5)]
    for i, f in enumerate(files):
        f.write_bytes(b"GIF89a\x01\x00\x01\x00\x00\x00\x00;")
        if i % 2:
            subprocess.run([EXIFTOOL, "-q", "-overwrite_original", "-XMP:Label=Red", str(f)], check=True)
    missing = tmp_path / "missing.gif"
    labels = image_get_capture_one_color_labels([*files, missing], batch_size=2)
    assert labels == {f: "Red" if i % 2 else "" for i, f in enumerate(files)}


def test_color_labels_skip_a_batch_that_fails(tmp_path):
    with patch("myutils.image.subprocess.run", side_effect=subprocess.TimeoutExpired("exiftool", 1)):
        assert image_get_capture_one_color_labels([tmp_path / "a.jpg"]) == {}
