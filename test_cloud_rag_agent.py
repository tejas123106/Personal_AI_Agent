
from unittest.mock import patch

from langchain_core.messages import (
    HumanMessage,
    AIMessage
)

from backend.agents.cloud_rag_agent import (
    cloud_rag_node
)

from backend.services.cloud_rag_service import (
    answer_document_question
)


def main():

    print("Testing cloud RAG agent...\n")

    sample_results = [
        {
            "document_id": 1,
            "filename": "ai_notes.pdf",
            "chunk_index": 0,
            "content": (
                "Machine learning allows computers "
                "to learn patterns from data."
            ),
            "metadata": {
                "page": 1
            },
            "similarity": 0.89
        }
    ]

    with patch(
        "backend.services.cloud_rag_service."
        "retrieve_cloud_documents",
        return_value=sample_results
    ) as retrieval:

        with patch(
            "backend.services.cloud_rag_service."
            "get_rag_llm"
        ) as mock_llm:

            mock_llm.return_value.invoke.return_value = (
                AIMessage(
                    content=(
                        "Machine learning allows "
                        "computers to learn from "
                        "data. [Source 1]"
                    )
                )
            )

            result = answer_document_question(
                telegram_user_id=123456789,
                question="What is machine learning?"
            )

            assert result["status"] == "success"

            assert "[Source 1]" in result["answer"]

            print("Answer generation: PASSED")

            assert (
                result["sources"][0]["filename"]
                == "ai_notes.pdf"
            )

            assert (
                result["sources"][0]["page"] == 1
            )

            print("Source references: PASSED")

            assert (
                retrieval.call_args.kwargs[
                    "telegram_user_id"
                ] == 123456789
            )

            print("User identity forwarding: PASSED")

            state = {
                "messages": [
                    HumanMessage(
                        content=(
                            "/rag What is machine learning?"
                        )
                    )
                ],
                "telegram_user_id": 123456789
            }

            agent_result = cloud_rag_node(state)

            assert agent_result["response"]

            assert agent_result["sources"]

            print("Cloud RAG node: PASSED")

    with patch(
        "backend.services.cloud_rag_service."
        "retrieve_cloud_documents",
        return_value=[]
    ):

        result = answer_document_question(
            telegram_user_id=123456789,
            question="Unknown information"
        )

        assert result["status"] == "no_context"

        assert not result["sources"]

        print("Missing context handling: PASSED")

    with patch(
        "backend.agents.cloud_rag_agent."
        "answer_document_question"
    ) as answer_service:

        result = cloud_rag_node({
            "messages": [
                HumanMessage(
                    content="Read my document"
                )
            ]
        })

        answer_service.assert_not_called()

        assert not result["sources"]

        print("Missing user identity blocked: PASSED")

    print("\nAll cloud RAG agent tests passed!")


if __name__ == "__main__":

    main()
