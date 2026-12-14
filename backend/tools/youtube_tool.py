
import re
from urllib.parse import urlparse, parse_qs

from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(message: str):

    urls = re.findall(
        r'https?://[^\s<>"]+',
        message
    )

    for url in urls:

        parsed = urlparse(url.rstrip(".,)"))
        host = parsed.hostname or ""
        video_id = None

        if host == "youtu.be":

            video_id = parsed.path.strip("/").split("/")[0]

        elif host in {
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com"
        }:

            if parsed.path == "/watch":

                video_id = parse_qs(
                    parsed.query
                ).get("v", [None])[0]

            elif parsed.path.startswith(
                ("/shorts/", "/embed/", "/live/")
            ):

                video_id = parsed.path.split("/")[2]

        if video_id and re.fullmatch(
            r"[A-Za-z0-9_-]{11}", video_id
        ):

            return video_id

    return None


def fetch_transcript(video_id: str):

    api = YouTubeTranscriptApi()

    transcript_list = api.list(video_id)

    try:

        transcript = transcript_list.find_transcript(
            ["en", "kn", "hi"]
        )

    except Exception:

        transcript = next(iter(transcript_list))

    fetched = transcript.fetch()

    return [
        {
            "text": item.text,
            "start": item.start,
            "duration": item.duration
        }
        for item in fetched
    ]
