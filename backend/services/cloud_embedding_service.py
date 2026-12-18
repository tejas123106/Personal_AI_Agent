
from functools import lru_cache

import numpy as np

from backend.config import config


@lru_cache(maxsize=1)
def get_embedding_model():

    runtime = config.CLOUD_EMBEDDING_RUNTIME

    if runtime == "fastembed":

        from fastembed import TextEmbedding

        return TextEmbedding(
            model_name=config.CLOUD_EMBEDDING_MODEL,
            cache_dir=config.FASTEMBED_CACHE_PATH,
            threads=2
        )

    if runtime == "sentence_transformers":

        from sentence_transformers import (
            SentenceTransformer
        )

        return SentenceTransformer(
            config.CLOUD_EMBEDDING_MODEL,
            device="cpu",
            trust_remote_code=False
        )

    raise ValueError(
        f"Unsupported embedding runtime: {runtime}"
    )


def normalize_embedding(embedding):

    vector = np.asarray(
        embedding,
        dtype=np.float32
    )

    if vector.shape != (
        config.CLOUD_EMBEDDING_DIMENSION,
    ):
        raise RuntimeError(
            "Unexpected embedding dimension."
        )

    if not np.isfinite(vector).all():
        raise RuntimeError(
            "Invalid embedding values."
        )

    norm = np.linalg.norm(vector)

    if norm == 0:
        raise RuntimeError(
            "Zero-length embedding."
        )

    return (vector / norm).tolist()


def generate_embeddings(texts: list[str]):

    if not texts:
        return []

    if any(
        not isinstance(text, str)
        or not text.strip()
        for text in texts
    ):
        raise ValueError(
            "Embedding texts cannot be empty."
        )

    model = get_embedding_model()

    if config.CLOUD_EMBEDDING_RUNTIME == "fastembed":

        embeddings = list(
            model.embed(
                texts,
                batch_size=16
            )
        )

    else:

        embeddings = model.encode(
            texts,
            batch_size=16,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        )

    return [
        normalize_embedding(embedding)
        for embedding in embeddings
    ]


def generate_embedding(text: str):

    return generate_embeddings([text])[0]


def get_embedding_dimension():

    return config.CLOUD_EMBEDDING_DIMENSION
