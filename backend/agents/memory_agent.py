
import re

from langchain_core.messages import AIMessage

from backend.workflows.state import AgentState

from backend.services.memory_service import (
    remember_information,
    list_saved_memories,
    forget_information,
    forget_all_information
)


def memory_node(state: AgentState):

    message = str(
        state["messages"][-1].content
    ).strip()

    lower_message = message.lower()

    thread_id = state["thread_id"]

    try:

        if lower_message == "/memories":

            memories = list_saved_memories(
                thread_id
            )

            if not memories:

                answer = "You have no saved memories."

            else:

                lines = ["Your saved memories:\n"]

                for memory in memories:

                    lines.append(
                        f'ID: {memory["id"]}\n'
                        f'Category: {memory["category"]}\n'
                        f'Memory: {memory["content"]}\n'
                    )

                answer = "\n".join(lines)

        elif lower_message == "/forget_all":

            answer = (
                "This will delete all your saved "
                "long-term memories.\n\n"
                "Use /forget_all confirm to proceed."
            )

        elif lower_message == "/forget_all confirm":

            count = forget_all_information(
                thread_id
            )

            answer = (
                f"Removed {count} saved memories."
            )

        elif lower_message.startswith("/forget "):

            memory_id = message.split(
                maxsplit=1
            )[1].strip()

            if not memory_id.isdigit():

                answer = (
                    "Usage: /forget MEMORY_ID\n"
                    "Example: /forget 5"
                )

            else:

                deleted = forget_information(
                    thread_id,
                    int(memory_id)
                )

                if deleted:

                    answer = (
                        f"Memory {memory_id} removed."
                    )

                else:

                    answer = "Memory not found."

        elif lower_message == "/forget":

            answer = (
                "Usage: /forget MEMORY_ID\n"
                "Use /memories to view memory IDs."
            )

        elif (
            lower_message.startswith("/remember ")
            or lower_message.startswith("remember that ")
            or lower_message.startswith("remember this:")
        ):

            content = re.sub(
                r"^(\/remember\s+|remember that\s+|remember this:\s*)",
                "",
                message,
                flags=re.IGNORECASE
            ).strip()

            if not content:

                answer = "Please provide information to remember."

            else:

                saved = remember_information(
                    thread_id=thread_id,
                    content=content,
                    category="general"
                )

                if saved:

                    answer = (
                        "Saved to long-term memory:\n\n"
                        f"{content}"
                    )

                else:

                    answer = (
                        "This information is already "
                        "in your memory."
                    )

        else:

            answer = (
                "Available memory commands:\n\n"
                "/remember INFORMATION\n"
                "/memories\n"
                "/forget MEMORY_ID\n"
                "/forget_all"
            )

    except ValueError as error:

        answer = str(error)

    except Exception as error:

        print(
            "Memory agent error:",
            type(error).__name__
        )

        answer = (
            "Unable to complete the memory operation. "
            "Use /memories to check the current state."
        )

    return {
        "messages": [
            AIMessage(content=answer)
        ],
        "response": answer,
        "sources": []
    }
