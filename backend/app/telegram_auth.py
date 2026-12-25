"""Verify Telegram Mini App identity before accessing catalogue user data."""

import hmac
import json
import os
import re
import time
from typing import Annotated
from urllib.parse import parse_qsl

from fastapi import Depends, HTTPException, Request, Response


INIT_DATA_HEADER = "X-Telegram-Init-Data"
MAX_INIT_DATA_LENGTH = 16_384
MAX_AGE_SECONDS = 24 * 60 * 60
FUTURE_TOLERANCE_SECONDS = 60
LOCAL_IDENTITY = 0
NO_STORE = {"Cache-Control": "private, no-store"}


def configured_bot_token() -> str | None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    mode = os.getenv("PERFUME_AUTH_MODE", "telegram" if token else "local").strip().lower()
    if mode == "local":
        return None
    if mode != "telegram":
        raise RuntimeError("PERFUME_AUTH_MODE must be local or telegram.")
    if not token:
        raise RuntimeError("Set the server secret TELEGRAM_BOT_TOKEN for Telegram mode.")
    return token


def verify_init_data(init_data: str, token: str, *, now: int | None = None) -> int:
    if not init_data or len(init_data) > MAX_INIT_DATA_LENGTH:
        raise ValueError("Invalid Telegram data length")
    pairs = parse_qsl(
        init_data, keep_blank_values=True, strict_parsing=True, errors="strict", max_num_fields=32,
    )
    fields = dict(pairs)
    if len(fields) != len(pairs) or any(
        not re.fullmatch(r"[a-zA-Z0-9_]+", key) or "\n" in value or "\r" in value
        for key, value in pairs
    ):
        raise ValueError("Invalid Telegram data fields")
    received_hash = fields.pop("hash", "")
    if not re.fullmatch(r"[0-9a-f]{64}", received_hash):
        raise ValueError("Missing Telegram data hash")
    signed = "\n".join(f"{key}={fields[key]}" for key in sorted(fields))
    secret = hmac.digest(b"WebAppData", token.encode("utf-8"), "sha256")
    expected = hmac.digest(secret, signed.encode("utf-8"), "sha256").hex()
    if not hmac.compare_digest(received_hash, expected):
        raise ValueError("Invalid Telegram signature")

    auth_date = fields.get("auth_date", "")
    if not re.fullmatch(r"[0-9]{1,12}", auth_date):
        raise ValueError("Missing Telegram auth date")
    age = (int(time.time()) if now is None else now) - int(auth_date)
    if not -FUTURE_TOLERANCE_SECONDS <= age <= MAX_AGE_SECONDS:
        raise ValueError("Telegram data expired or dated in the future")

    user = json.loads(fields.get("user", "null"))
    identity = user.get("id") if isinstance(user, dict) else None
    if type(identity) is not int or not 0 < identity < 2 ** 52:
        raise ValueError("Missing Telegram user ID")
    return identity


def telegram_auth_error() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Открой приложение заново через кнопку в чате с ботом Telegram.",
        headers=NO_STORE,
    )


def optional_telegram_user(request: Request, response: Response) -> int | None:
    response.headers.update(NO_STORE)
    token = configured_bot_token()
    signed = request.headers.getlist(INIT_DATA_HEADER)
    if token is None:
        if signed:
            raise HTTPException(503, "Авторизация Telegram на сервере пока не настроена.", headers=NO_STORE)
        return LOCAL_IDENTITY
    if not signed:
        return None
    if len(signed) != 1:
        raise telegram_auth_error()
    try:
        return verify_init_data(signed[0], token)
    except (ValueError, RecursionError):
        raise telegram_auth_error() from None


OptionalTelegramUser = Annotated[int | None, Depends(optional_telegram_user)]


def require_telegram_user(identity: OptionalTelegramUser) -> int:
    if identity is None:
        raise telegram_auth_error()
    return identity


TelegramUser = Annotated[int, Depends(require_telegram_user)]
