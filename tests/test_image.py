import subprocess
from datetime import datetime
from unittest.mock import patch

import pytest

from myutils.image import exif_set_datetime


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
