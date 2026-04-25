from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import PROJECT_ROOT, AppSettings, load_settings
from app.routes.pages import router as pages_router


def create_app(settings: AppSettings | None = None) -> FastAPI:
    resolved_settings = settings or load_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        resolved_settings.ensure_directories()
        app.state.settings = resolved_settings
        app.state.templates = Jinja2Templates(
            directory=str(PROJECT_ROOT / "app" / "templates")
        )
        yield

    app = FastAPI(title="SkillCheck", lifespan=lifespan)
    app.mount(
        "/static",
        StaticFiles(directory=str(PROJECT_ROOT / "app" / "static")),
        name="static",
    )
    app.mount(
        "/artifacts",
        StaticFiles(directory=str(resolved_settings.output_dir)),
        name="artifacts",
    )
    app.include_router(pages_router)
    return app


app = create_app()
