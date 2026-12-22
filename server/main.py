from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import StreamingResponse
import asyncio

from server.lib.ollama import check_ollama, get_ollama_models
from server.lib.fetch import fetch_model
from server.lib.paths import DATA_DIR, get_init_file_path, get_log_file_path
from server.lib.json import load_json

from server.schemas import (
    InitProjectRequest,
    FilterRequest,
    AnalyzeMiddlewareRequest,
    AnalyzeRoutesRequest,
    AnalyzeFunctionsRequest,
    GenerateUSRequest,

    InitProjectResponse,
    FilterResponse,
    AnalyzeMiddlewareResponse,
    AnalyzeRoutesResponse,
    AnalyzeFunctionsResponse,
    GenerateUSResponse,
    EntrySummary,
    EntryDetail,
)

from server.pipeline.init import init_project
from server.pipeline.filter import filter_project
from server.pipeline.analyze_middleware import analyze_middleware
from server.pipeline.analyze_routes import analyze_routes
from server.pipeline.analyze_functions import analyze_functions
from server.pipeline.generate_us import generate_us

app = FastAPI(title="LUSE API")


# ─── Health ───────────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {"message": "LUSE API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/ollama/health")
async def ollama_health_check():
    success = await check_ollama()
    return {"status": "healthy" if success else "down"}


@app.get("/ollama/models")
async def get_ollama_models_endpoint():
    return await get_ollama_models()


# ─── Logs ─────────────────────────────────────────────────────────────────────

@app.get("/logs/stream")
async def stream_logs_endpoint(entry_id: str):

    async def event_generator():
        log_file = get_log_file_path(entry_id)
        last_pos = 0

        while True:
            if log_file.exists():
                with open(log_file, "r", encoding="utf-8") as f:
                    f.seek(last_pos)
                    new = f.read()
                    last_pos = f.tell()

                if new:
                    for line in new.splitlines():
                        yield f"data: {line}\n\n"

            yield ": ping\n\n"
            await asyncio.sleep(0.2)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )


# ─── UI: Entries ──────────────────────────────────────────────────────────────

@app.get("/entries", response_model=list[EntrySummary])
async def get_entries_endpoint():
    if not DATA_DIR.is_dir():
        return []

    entries = []
    for entry_dir in sorted(DATA_DIR.iterdir(), reverse=True):
        if not entry_dir.is_dir():
            continue
        init_path = entry_dir / "init.json"
        if not init_path.is_file():
            continue
        init = load_json(init_path)
        entries.append({
            "entry_id": entry_dir.name,
            "project_path": init.get("project_path", ""),
            "version": init.get("version", ""),
            "model": init.get("model", ""),
            "created_at": init.get("created_at", ""),
            "status": _get_status(entry_dir.name),
        })
    return entries


@app.get("/entries/{entry_id}", response_model=EntryDetail)
async def get_entry_detail(entry_id: str):
    init = load_json(get_init_file_path(entry_id))
    if not isinstance(init, dict):
        raise HTTPException(404, "Entry not found")

    entry_dir = DATA_DIR / entry_id
    detail = {
        "entry_id": entry_id,
        "project_path": init.get("project_path", ""),
        "version": init.get("version", ""),
        "model": init.get("model", ""),
        "created_at": init.get("created_at", ""),
        "status": _get_status(entry_id),
    }

    for key, filename in [
        ("user_stories", "generated_us.json"),
    ]:
        path = entry_dir / filename
        if path.is_file():
            detail[key] = load_json(path)

    return detail


# ─── Pipeline ─────────────────────────────────────────────────────────────────

@app.post("/init-project", response_model=InitProjectResponse)
async def init_project_endpoint(body: InitProjectRequest):
    return await init_project(project_path=body.project_path, model=body.model)


@app.post("/filter-project", response_model=FilterResponse)
async def filter_project_endpoint(body: FilterRequest):
    results = await filter_project(entry_id=body.entry_id)
    return {"entry_id": body.entry_id, "results": results}


@app.post("/analyze-middleware", response_model=AnalyzeMiddlewareResponse)
async def analyze_middleware_endpoint(request: Request, body: AnalyzeMiddlewareRequest):
    results = await analyze_middleware(
        request=request,
        entry_id=body.entry_id,
        model=body.model or fetch_model(body.entry_id),
    )
    return {"entry_id": body.entry_id, "results": results}


@app.post("/analyze-routes", response_model=AnalyzeRoutesResponse)
async def analyze_routes_endpoint(request: Request, body: AnalyzeRoutesRequest):
    results = await analyze_routes(
        request=request,
        entry_id=body.entry_id,
        model=body.model or fetch_model(body.entry_id),
    )
    return {"entry_id": body.entry_id, "results": results}


@app.post("/analyze-functions", response_model=AnalyzeFunctionsResponse)
async def analyze_functions_endpoint(request: Request, body: AnalyzeFunctionsRequest):
    results = await analyze_functions(
        request=request,
        entry_id=body.entry_id,
        model=body.model or fetch_model(body.entry_id),
    )
    return {"entry_id": body.entry_id, "results": results}


@app.post("/generate-us", response_model=GenerateUSResponse)
async def generate_us_endpoint(request: Request, body: GenerateUSRequest):
    results = await generate_us(
        request=request,
        entry_id=body.entry_id,
        model=body.model or fetch_model(body.entry_id),
    )
    return {"entry_id": body.entry_id, "results": results}


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _get_status(entry_id: str) -> str:
    d = DATA_DIR / entry_id
    if not d.is_dir():
        return "init"
    for fname, status in [
        ("generated_us.json", "generated"),
        ("functions.json", "functions"),
        ("routes.json", "routes"),
        ("middleware.json", "middleware"),
        ("filter.json", "filtered"),
    ]:
        if (d / fname).is_file():
            return status
    return "init"