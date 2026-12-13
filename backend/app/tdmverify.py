import httpx
from fastapi import HTTPException

from app.config import get_settings

SERVICE_UNAVAILABLE = HTTPException(
    status_code=503, detail="Verification service is unavailable, try again later"
)


def enabled() -> bool:
    return bool(get_settings().tdmverify_url)


async def _post(path: str, payload: dict) -> httpx.Response:
    settings = get_settings()
    url = settings.tdmverify_url.rstrip("/") + path
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(15.0)) as client:
            return await client.post(
                url, json=payload, headers={"X-Api-Key": settings.tdmverify_key}
            )
    except httpx.HTTPError as exc:
        raise SERVICE_UNAVAILABLE from exc


async def send_code(phone: str, purpose: str) -> None:
    response = await _post("/api/v1/codes/send", {"phone": phone, "purpose": purpose})
    if response.status_code == 429:
        retry_after = response.headers.get("Retry-After", "60")
        raise HTTPException(
            status_code=429,
            detail=f"Too many codes requested, retry in {retry_after} seconds",
        )
    if response.status_code != 200:
        raise SERVICE_UNAVAILABLE
    body_status = response.json().get("status")
    if body_status == "bot_not_started":
        raise HTTPException(
            status_code=400,
            detail="Open the TDMVerify bot in TDM, press 'Start chat', then request the code again",
        )
    if body_status != "sent":
        raise SERVICE_UNAVAILABLE


async def check_code(phone: str, code: str, purpose: str) -> bool:
    response = await _post(
        "/api/v1/codes/check", {"phone": phone, "code": code, "purpose": purpose}
    )
    if response.status_code != 200:
        raise SERVICE_UNAVAILABLE
    return response.json().get("valid") is True
