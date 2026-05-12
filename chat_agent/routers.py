import json

from fastapi.routing import APIRouter
from starlette import status

from data.search_data import SearchData
from src.update_embed_text import UpdateEmbedText
from fastapi.exceptions import HTTPException
from src.search_embed_text import SearchEmbedText
from src.query_chat_ollama import QueryChatOllama
router = APIRouter()


@router.get("/update", tags=["root"])
async def update():
    try:
        ob = UpdateEmbedText()
        result = ob.update()
        if not result:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Not update")
    except HTTPException as e:
        return {
            "status": e.status_code,
            "success": False,
            "data": None,
            "error": e.detail
        }
    return {
        "status": status.HTTP_200_OK,
        "success": True,
        "data": None,
        "error": None
    }

@router.get("/create", tags=["root"])
async def create():
    try:
        ob = SearchEmbedText()
        result = ob.create_search_model()
        if not result:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Create query is error"
            )
    except HTTPException as e:
        return {
            "status": e.status_code,
            "success": False,
            "data": e.detail,
            "error": e.detail
        }
    return {
        "status": status.HTTP_200_OK,
        "success": True,
        "data": result,
        "error": None
    }
@router.post("/search", tags=["root"])
async def search(body: SearchData):
    try:
        ob = SearchEmbedText()
        result = ob.search(query=body.query, k=100)
        if len(result) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No results found for your query %s" % body.query
            )
    except HTTPException as e:
        return {
            "status": e.status_code,
            "success": False,
            "data": e.detail,
            "error": e.detail
        }
    return {
        "status": status.HTTP_200_OK,
        "success": True,
        "data": result,
        "error": None
    }


@router.post("/chat", tags=["root"])
async def chat(body: SearchData):
    try:
        ob = QueryChatOllama()
        result = ob.query(body.query)
    except HTTPException as e:
        return {
            "status": e.status_code,
            "success": False,
            "data": e.detail,
            "error": e.detail
        }
    return {
        "status": status.HTTP_200_OK,
        "success": True,
        "data": result,
        "error": None
    }
