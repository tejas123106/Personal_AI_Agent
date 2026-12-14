
import json
import hashlib

from pathlib import Path
from langchain_core.documents import Document
from langchain_chroma import Chroma

from backend.config import config
from backend.rag.embeddings import embeddings
from backend.tools.youtube_tool import fetch_transcript


BASE_DIR = Path(__file__).resolve().parents[2]

TRANSCRIPT_DIR = BASE_DIR / "data" / "transcripts"

TRANSCRIPT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def get_youtube_store(thread_id, video_id):

    collection_id = hashlib.sha256(
        f"{thread_id}:{video_id}".encode("utf-8")
    ).hexdigest()[:32]

    return Chroma(
        collection_name=f"youtube_{collection_id}",
        embedding_function=embeddings,
        persist_directory=config.CHROMA_DB_PATH
    )


def load_transcript(video_id):

    file_path = TRANSCRIPT_DIR / f"{video_id}.json"

    if file_path.exists():

        return json.loads(
            file_path.read_text(encoding="utf-8")
        )

    transcript = fetch_transcript(video_id)

    file_path.write_text(
        json.dumps(
            transcript,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    return transcript


def prepare_video(video_id, thread_id):

    transcript = load_transcript(video_id)

    if not transcript:
        raise ValueError("The transcript is empty.")

    store = get_youtube_store(thread_id, video_id)

    if store.get(limit=1)["ids"]:
        return store

    documents = []
    ids = []

    # Group every 15 caption segments
    for index in range(0, len(transcript), 15):

        segments = transcript[index:index + 15]

        text = " ".join(
            segment["text"]
            for segment in segments
        )

        start = int(segments[0]["start"])

        documents.append(
            Document(
                page_content=text,
                metadata={
                    "video_id": video_id,
                    "timestamp": start,
                    "url": (
                        f"https://www.youtube.com/watch?"
                        f"v={video_id}&t={start}s"
                    )
                }
            )
        )

        ids.append(f"{video_id}_{index}")

    store.add_documents(
        documents,
        ids=ids
    )

    return store


def retrieve_video_content(
    video_id,
    thread_id,
    question,
    k=4
):

    store = prepare_video(
        video_id,
        thread_id
    )

    return store.similarity_search(
        question,
        k=k
    )
