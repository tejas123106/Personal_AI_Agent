
import numpy as np

from fastembed import TextEmbedding

from sentence_transformers import (
    SentenceTransformer
)


MODEL_NAME = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

texts = [
    "Python is a programming language.",
    "Machine learning uses training data.",
    "My favourite language is Python.",
    "Artificial intelligence and deep learning.",
    "Google Calendar stores scheduled events."
]


def cosine_similarity(a, b):

    a = np.asarray(a)
    b = np.asarray(b)

    return float(
        np.dot(a, b)
        / (
            np.linalg.norm(a)
            * np.linalg.norm(b)
        )
    )


def main():

    print("Loading Sentence Transformers...")

    old_model = SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )

    old_embeddings = old_model.encode(
        texts,
        normalize_embeddings=True
    )

    print("Loading FastEmbed...")

    new_model = TextEmbedding(
        model_name=MODEL_NAME,
        threads=2
    )

    new_embeddings = list(
        new_model.embed(texts)
    )

    scores = []

    for i, text in enumerate(texts):

        assert len(old_embeddings[i]) == 384
        assert len(new_embeddings[i]) == 384

        similarity = cosine_similarity(
            old_embeddings[i],
            new_embeddings[i]
        )

        scores.append(similarity)

        print(
            f"Text {i + 1}: "
            f"Similarity = {similarity:.6f}"
        )

    print(
        f"\nMinimum similarity: {min(scores):.6f}"
    )

    assert min(scores) >= 0.99, (
        "Embedding compatibility check failed."
    )

    print(
        "Basic embedding compatibility test passed."
    )


if __name__ == "__main__":

    main()
