from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from app.database import (
    create_table,
    save_articles,
    get_articles,
    get_article_by_id
)
from fastapi import HTTPException

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    save_articles()
    yield

app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="app/templates")

@app.get("/")
async def home(request: Request):
    articles = get_articles()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"articles": articles}
    )

@app.get("/articles")
async def articles_page(request: Request):
    articles = get_articles()

    return templates.TemplateResponse(
        request=request,
        name="articles.html",
        context={"articles": articles}
    )

@app.get("/articles/{article_id}")
async def article_page(request: Request, article_id: int):
    article = get_article_by_id(article_id)

    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")

    return templates.TemplateResponse(
        request=request,
        name="article.html",
        context={"article": article}
    )