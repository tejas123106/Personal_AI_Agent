
import pytest

from backend.services.cloud_youtube_service import (
    extract_video_id
)


@pytest.mark.parametrize(
    "url",
    [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQ",
        "https://www.youtube.com/shorts/dQw4w9WgXcQ",
        "https://www.youtube.com/embed/dQw4w9WgXcQ",
        "https://www.youtube.com/live/dQw4w9WgXcQ"
    ]
)
def test_valid_youtube_urls(url):

    assert extract_video_id(url) == "dQw4w9WgXcQ"


@pytest.mark.parametrize(
    "url",
    [
        "",
        "invalid",
        "https://google.com",
        "https://youtube.com.fake.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/invalid",
        "https://www.youtube.com/watch"
    ]
)
def test_invalid_youtube_urls(url):

    with pytest.raises(ValueError):

        extract_video_id(url)
