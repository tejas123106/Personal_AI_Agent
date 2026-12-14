
from langchain_core.messages import AIMessage

from backend.workflows.state import AgentState

from backend.services.multi_agent_service import (
    execute_multiple_tasks
)

from backend.services.response_aggregator import (
    aggregate_responses
)


def multi_agent_node(state: AgentState):

    message = str(
        state["messages"][-1].content
    )

    tasks = state.get("tasks", [])

    try:

        if not tasks:

            answer = (
                "No valid tasks were identified. "
                "Please rephrase your request."
            )

            return {
                "messages": [AIMessage(content=answer)],
                "response": answer,
                "sources": [],
                "tasks": []
            }

        results = execute_multiple_tasks(
            tasks=tasks,
            state=state
        )

        output = aggregate_responses(
            original_message=message,
            results=results
        )

        answer = output["response"]

        update = {
            "messages": [
                AIMessage(content=answer)
            ],
            "response": answer,
            "sources": output["sources"],
            "tasks": []
        }

        for result in results:

            if result.get("video_id"):

                update["video_id"] = result["video_id"]

        return update

    except Exception as error:

        print(
            "Multi-agent error:",
            type(error).__name__
        )

        answer = (
            "Unable to complete the multi-agent request. "
            "Please try the tasks individually."
        )

        return {
            "messages": [AIMessage(content=answer)],
            "response": answer,
            "sources": [],
            "tasks": []
        }
