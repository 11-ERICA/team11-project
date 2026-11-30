import pytest
from PIL import Image

from hilite.core import (
    load_image,
    enhance_document,
    crop_regions,
    make_review_sheet,
)


def test_load_image_returns_rgb(tmp_path):
    path = tmp_path / "gray.png"
    Image.new("L", (100, 100), 128).save(path)

    image = load_image(path)

    assert image.mode == "RGB"
    assert image.size == (100, 100)


def test_load_image_missing_file():
    with pytest.raises(FileNotFoundError):
        load_image("nonexistent_image.png")


def test_load_image_invalid_file(tmp_path):
    path = tmp_path / "invalid.png"
    path.write_text("This is not an image")

    with pytest.raises(ValueError):
        load_image(path)


def test_enhance_document_preserves_size():
    image = Image.new("RGB", (100, 80), "white")
    enhanced = enhance_document(image)

    assert enhanced.size == image.size
    assert enhanced.mode == "RGB"
    assert image.getpixel((0, 0)) == (255, 255, 255)


def test_crop_regions_returns_correct_number():
    image = Image.new("RGB", (200, 200), "yellow")

    crops = crop_regions(
        image,
        [(20, 20, 60, 60), (100, 100, 150, 150)],
        margin=0,
    )

    assert len(crops) == 2
    assert crops[0].size == (40, 40)
    assert crops[1].size == (50, 50)


def test_crop_regions_rejects_negative_margin():
    image = Image.new("RGB", (100, 100))

    with pytest.raises(ValueError):
        crop_regions(image, [(10, 10, 50, 50)], margin=-1)


def test_crop_regions_rejects_invalid_box():
    image = Image.new("RGB", (100, 100))

    with pytest.raises(ValueError):
        crop_regions(image, [(10, 10, 120, 50)])


def test_make_review_sheet_saves_image(tmp_path):
    crops = [
        Image.new("RGB", (50, 30), "yellow"),
        Image.new("RGB", (40, 20), "white"),
    ]

    output = tmp_path / "review.png"
    result = make_review_sheet(crops, output)

    assert result == str(output)
    assert output.exists()

    with Image.open(output) as sheet:
        assert sheet.size == (50, 50)


def test_make_review_sheet_rejects_empty_crops(tmp_path):
    with pytest.raises(ValueError):
        make_review_sheet([], tmp_path / "empty.png")
