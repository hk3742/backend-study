from fastapi import FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.router.auth import router as auth_router
from app.router.users import router as users_router

app = FastAPI(title="LikeLion Backend Study")
app.include_router(users_router)
app.include_router(auth_router)


@app.get("/", tags=["root"])
def read_root() -> dict[str, str]:
    return {"message": "Hello World"}


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok", "project_name": "2026 Fall Backend"}


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    if request.url.path in {"/login", "/signup"}:
        # Validation inputs can contain the password, including in malformed request bodies.
        fields = [{key: error[key] for key in ("loc", "type")} for error in exc.errors()]
        return JSONResponse(status_code=422, content={"detail": fields})
    return await request_validation_exception_handler(request, exc)
