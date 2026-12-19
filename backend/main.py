
from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form,
    Depends
)

from pydantic import BaseModel, Field
from langchain_core.messages import HumanMessage
from starlette.concurrency import run_in_threadpool

from backend.config import config
from backend.workflows.graph import agent_graph

from backend.routes.google_auth import (
    router as google_auth_router
)

from backend.services.api_security_service import (
    verify_backend_api_key,
    restrict_legacy_api
)

from backend.services.file_service import (
    process_uploaded_file,
    MAX_FILE_SIZE
)


# FastAPI application

app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    description="Multi-Agent Personal AI Assistant",
    docs_url=None if config.PUBLIC_MODE else "/docs",
    redoc_url=None if config.PUBLIC_MODE else "/redoc",
    openapi_url=None if config.PUBLIC_MODE else "/openapi.json"
)

app.include_router(google_auth_router)


# Chat request model

class ChatRequest(BaseModel):

    message: str = Field(min_length=1)

    thread_id: str = Field(
        default="user_001",
        min_length=1
    )


# Home endpoint

@app.get("/")
def home():

    return {
        "message": "Personal AI Agent Backend is Running",
        "status": "success"
    }


# Health check endpoint

@app.get("/health")
def health_check():

    return {
        "status": "running",
        "model": (
            config.GROQ_MODEL
            if config.LLM_PROVIDER == "groq"
            else config.OLLAMA_MODEL
        ),
        "llm_provider": config.LLM_PROVIDER,
        "framework": "LangGraph",
        "memory_provider": config.MEMORY_PROVIDER,
        "rag_provider": config.RAG_PROVIDER,
        "public_mode": config.PUBLIC_MODE
    }


# Protected document upload endpoint

@app.post(
    "/upload",
    dependencies=[
        Depends(restrict_legacy_api),
        Depends(verify_backend_api_key)
    ]
)
async def upload_document(
    file: UploadFile = File(...),
    thread_id: str = Form("user_001")
):

    try:

        content = await file.read(
            MAX_FILE_SIZE + 1
        )

        if len(content) > MAX_FILE_SIZE:

            raise HTTPException(
                status_code=413,
                detail="Maximum file size is 20 MB."
            )

        result = await run_in_threadpool(
            process_uploaded_file,
            file.filename or "document",
            content,
            thread_id
        )

        return result

    except HTTPException:
        raise

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:

        print(f"Upload error: {type(e).__name__}")

        raise HTTPException(
            status_code=500,
            detail="Document processing failed."
        )

    finally:

        await file.close()


# Protected chat endpoint

@app.post(
    "/chat",
    dependencies=[
        Depends(restrict_legacy_api),
        Depends(verify_backend_api_key)
    ]
)
def chat(request: ChatRequest):

    try:

        graph_config = {
            "configurable": {
                "thread_id": request.thread_id
            }
        }

        result = agent_graph.invoke(
            {
                "messages": [
                    HumanMessage(
                        content=request.message
                    )
                ],
                "thread_id": request.thread_id,
                "sources": []
            },
            config=graph_config
        )

        return {
            "question": request.message,
            "answer": result["response"],
            "intent": result["intent"],
            "thread_id": request.thread_id,
            "model": (
                config.GROQ_MODEL
                if config.LLM_PROVIDER == "groq"
                else config.OLLAMA_MODEL
            ),
            "sources": result.get("sources", [])
        }

    except Exception as e:

        print(f"Agent error: {type(e).__name__}")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the request."
        )
