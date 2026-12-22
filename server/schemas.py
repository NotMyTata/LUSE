# server/schemas.py
from pydantic import BaseModel, Field
from datetime import datetime


# ─── Requests ─────────────────────────────────────────────────────────────────

class InitProjectRequest(BaseModel):
    project_path: str
    model: str


class FilterRequest(BaseModel):
    entry_id: str


class AnalyzeMiddlewareRequest(BaseModel):
    entry_id: str
    model: str | None = None


class AnalyzeRoutesRequest(BaseModel):
    entry_id: str
    model: str | None = None


class AnalyzeFunctionsRequest(BaseModel):
    entry_id: str
    model: str | None = None


class GenerateUSRequest(BaseModel):
    entry_id: str
    model: str | None = None


# ─── Shared Models ────────────────────────────────────────────────────────────

class FilterItem(BaseModel):
    routes: list[str]
    middleware: list[str]
    controllers: list[str]


class ControllerRef(BaseModel):
    namespace: str
    class_name: str = Field(alias="class")
    function: str


class RouteItem(BaseModel):
    method: str
    url: str
    controller: ControllerRef
    middleware: list[str]


class MiddlewareItem(BaseModel):
    file: str
    class_name: str = Field(alias="class")
    alias: str
    group: str
    desc: str
    is_global: bool = Field(alias="global")


class FunctionItem(BaseModel):
    class_name: str = Field(alias="class")
    function: str
    desc: str
    middleware: list[str]


# ─── Responses ────────────────────────────────────────────────────────────────

class InitProjectResponse(BaseModel):
    entry_id: str
    project_path: str
    version: str
    model: str
    created_at: datetime


class FilterResponse(BaseModel):
    entry_id: str
    results: FilterItem


class AnalyzeMiddlewareResponse(BaseModel):
    entry_id: str
    results: list[MiddlewareItem]


class AnalyzeRoutesResponse(BaseModel):
    entry_id: str
    results: list[RouteItem]


class AnalyzeFunctionsResponse(BaseModel):
    entry_id: str
    results: list[FunctionItem]


class GenerateUSResponse(BaseModel):
    entry_id: str
    results: list[str]   


class EntrySummary(BaseModel):
    entry_id: str
    project_path: str
    version: str
    model: str
    created_at: str
    status: str


class EntryDetail(BaseModel):
    entry_id: str
    project_path: str
    version: str
    model: str
    created_at: str
    status: str
    user_stories: list[str] | None = None