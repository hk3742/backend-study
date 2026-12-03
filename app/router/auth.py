import os
import secrets
from typing import Annotated

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from psycopg.errors import UniqueViolation

from app.model.auth import Login, Signup
from app.model.users import UserResponse
from app.repository import sessions_repository, user_repository

router = APIRouter(tags=["auth"])
cookie_name = "study.sid"
hasher = PasswordHasher()
dummy_hash = hasher.hash(secrets.token_urlsafe(32))


def check_csrf(x_study_csrf: Annotated[str | None, Header()] = None):
    # A browser can only send this custom header cross-origin after a CORS preflight.
    if x_study_csrf != "1":
        raise HTTPException(403, "Missing CSRF header")


@router.post(
    "/signup", status_code=201, response_model=UserResponse, dependencies=[Depends(check_csrf)]
)
def signup(body: Signup):
    password_hash = hasher.hash(body.password.get_secret_value())
    try:
        return user_repository.create_user(body.name, str(body.email), password_hash)
    except UniqueViolation as exc:
        if exc.diag.constraint_name != "users_email_key":
            raise
        raise HTTPException(409, "Email already exists") from exc


@router.post("/login", dependencies=[Depends(check_csrf)])
def login(body: Login, request: Request, response: Response):
    user = sessions_repository.credentials(str(body.email))
    stored = user["password_hash"] if user else None
    candidate_hash = dummy_hash if stored in (None, "!dummy-no-login") else stored
    try:
        hasher.verify(candidate_hash, body.password.get_secret_value())
    except VerifyMismatchError:
        raise HTTPException(401, "Invalid email or password") from None
    if candidate_hash == dummy_hash:
        raise HTTPException(401, "Invalid email or password")
    token = secrets.token_urlsafe(32)
    sessions_repository.replace(request.cookies.get(cookie_name), token, user["id"])
    response.set_cookie(
        cookie_name,
        token,
        max_age=1800,
        httponly=True,
        secure=os.getenv("STUDY_LOCAL_HTTP") != "1",
        samesite="lax",
    )
    return {"status": "ok"}


def authenticated_user(request: Request):
    token = request.cookies.get(cookie_name)
    user = sessions_repository.current_user(token) if token else None
    if user is None:
        raise HTTPException(401, "Valid session required")
    return user


@router.get("/me", response_model=UserResponse)
def me(user: Annotated[dict, Depends(authenticated_user)]):
    return user


@router.post("/logout", status_code=204, dependencies=[Depends(check_csrf)])
def logout(request: Request):
    if token := request.cookies.get(cookie_name):
        sessions_repository.revoke(token)
    response = Response(status_code=204)
    response.delete_cookie(cookie_name, httponly=True, secure=os.getenv("STUDY_LOCAL_HTTP") != "1")
    return response