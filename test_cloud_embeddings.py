
import numpy as np

from backend.services.cloud_embedding_service import (
    generate_embedding,
    generate_embeddings,
    get_embedding_dimension
)


def main():

    print("Testing cloud-compatible embeddings...\n")

    dimension = get_embedding_dimension()

    print("Embedding dimension:", dimension)

    assert dimension == 384

    print("Dimension test: PASSED")

    text = "Artificial intelligence is a technology."

    embedding = generate_embedding(text)

    assert len(embedding) == dimension

    print("Single embedding: PASSED")

    texts = [
        "Machine learning is a branch of AI.",
        "Artificial intelligence includes machine learning.",
        "I like eating pizza."
    ]

    embeddings = generate_embeddings(texts)

    assert len(embeddings) == 3

    assert all(
        len(vector) == dimension
        for vector in embeddings
    )

    print("Batch embeddings: PASSED")

    similarity_1 = float(
        np.dot(embeddings[0], embeddings[1])
    )

    similarity_2 = float(
        np.dot(embeddings[0], embeddings[2])
    )

    print("\nSemantic similarity test:")

    print(
        "Related sentences:",
        round(similarity_1, 4)
    )

    print(
        "Unrelated sentences:",
        round(similarity_2, 4)
    )

    assert similarity_1 > similarity_2

    print("Semantic similarity: PASSED")

    print("\nAll embedding tests passed!")


if __name__ == "__main__":
    main()
