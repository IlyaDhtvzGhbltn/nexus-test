from fastapi import APIRouter, Depends, Form, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app import tdmverify
from app.audit import log_operator
from app.models import User
from app.schemas import PasswordResetConfirm, PasswordResetSend, Token, UserOut
from app.security import create_access_token, get_current_user, hash_password, verify_password

router = APIRouter(prefix="/api/auth")

INVALID_CREDENTIALS = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect login or password"
)


@router.get("/features")
async def features():
    return {"two_factor": tdmverify.enabled()}


def _require_phone(user: User) -> str:
    if not user.phone:
        raise HTTPException(
            status_code=403,
            detail="Two-factor auth is enforced, but no phone is set for this account. "
                   "Ask an administrator to add your phone number.",
        )
    return user.phone


@router.post("/login")
async def login(form: OAuth2PasswordRequestForm = Depends(), code: str | None = Form(None)):
    user = await User.get_or_none(login=form.username)
    if user is None or not user.is_active or not verify_password(form.password, user.hashed_password):
        raise INVALID_CREDENTIALS

    if not tdmverify.enabled():
        return Token(access_token=create_access_token(user))

    phone = _require_phone(user)
    if code is None:
        await tdmverify.send_code(phone, "login")
        return {"two_factor_required": True}
    if not await tdmverify.check_code(phone, code, "login"):
        raise HTTPException(status_code=401, detail="Invalid or expired code")
    return Token(access_token=create_access_token(user))


@router.post("/password-reset/send")
async def password_reset_send(payload: PasswordResetSend):
    if not tdmverify.enabled():
        raise HTTPException(status_code=404, detail="Password reset is disabled")
    user = await User.get_or_none(login=payload.login)
    if user is None or not user.is_active or not user.phone:
        raise HTTPException(
            status_code=400, detail="Password reset is not available for this account"
        )
    await tdmverify.send_code(user.phone, "password_reset")
    return {"status": "sent"}


@router.post("/password-reset/confirm")
async def password_reset_confirm(payload: PasswordResetConfirm):
    if not tdmverify.enabled():
        raise HTTPException(status_code=404, detail="Password reset is disabled")
    user = await User.get_or_none(login=payload.login)
    if user is None or not user.is_active or not user.phone:
        raise HTTPException(
            status_code=400, detail="Password reset is not available for this account"
        )
    if not await tdmverify.check_code(user.phone, payload.code, "password_reset"):
        raise HTTPException(status_code=401, detail="Invalid or expired code")
    user.hashed_password = hash_password(payload.new_password)
    await user.save()
    await log_operator(user, "user.password_reset", f"user {user.login}")
    return {"status": "ok"}


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return UserOut(
        id=user.id,
        login=user.login,
        is_active=user.is_active,
        is_superadmin=user.is_superadmin,
        created_at=user.created_at,
        phone=user.phone,
    )
