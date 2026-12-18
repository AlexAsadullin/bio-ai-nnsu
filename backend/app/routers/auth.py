import hashlib
import hmac
import os
import secrets
from typing import Optional

from fastapi import APIRouter, Depends, File, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, UserSession
from app.schemas import AuthResponse, LoginRequest, ProfileUpdateRequest, RegisterRequest, UserOut

router = APIRouter(prefix="/api/auth", tags=["auth"])

AVATARS_DIR = os.getenv("AVATARS_DIR", "/app/uploads/avatars")


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected = stored_hash.split("$", 1)
    except ValueError:
        return False
    computed = hash_password(password, salt).split("$", 1)[1]
    return hmac.compare_digest(computed, expected)


def get_optional_user(
    authorization: Optional[str] = Header(default=None),
    token: Optional[str] = None,
    db: Session = Depends(get_db),
) -> Optional[User]:
    raw_token = None
    if authorization and authorization.startswith("Bearer "):
        raw_token = authorization.split(" ", 1)[1].strip()
    elif token:
        raw_token = token.strip()
    if not raw_token:
        return None
    sess = db.query(UserSession).filter(UserSession.token == raw_token).first()
    if not sess:
        return None
    return sess.user


def get_current_user(user: Optional[User] = Depends(get_optional_user)) -> User:
    if not user:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    return user


@router.post("/register", response_model=AuthResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if "@" not in email or "." not in email:
        raise HTTPException(status_code=400, detail="Введите корректную электронную почту")
    if len(payload.name.strip()) < 2:
        raise HTTPException(status_code=400, detail="Введите имя (минимум 2 символа)")
    if len(payload.unn_group.strip()) < 2:
        raise HTTPException(status_code=400, detail="Укажите номер группы ННГУ")
    if len(payload.password) < 6:
        raise HTTPException(status_code=400, detail="Пароль должен содержать минимум 6 символов")
    if payload.password != payload.password_confirm:
        raise HTTPException(status_code=400, detail="Пароли не совпадают")

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="Пользователь с такой почтой уже зарегистрирован")

    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        name=payload.name.strip(),
        unn_group=payload.unn_group.strip(),
        study_program=payload.study_program.strip() or "06.03.01 Биология",
    )
    db.add(user)
    db.flush()

    token = secrets.token_hex(32)
    db.add(UserSession(token=token, user_id=user.id))
    db.commit()
    db.refresh(user)
    return AuthResponse(token=token, user=user)


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверная почта или пароль")

    token = secrets.token_hex(32)
    db.add(UserSession(token=token, user_id=user.id))
    db.commit()
    return AuthResponse(token=token, user=user)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.put("/profile", response_model=UserOut)
def update_profile(
    payload: ProfileUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    new_email = payload.email.strip().lower()
    if "@" not in new_email:
        raise HTTPException(status_code=400, detail="Некорректная электронная почта")
    if new_email != user.email:
        exists = db.query(User).filter(User.email == new_email).first()
        if exists:
            raise HTTPException(status_code=409, detail="Эта почта уже занята")
        user.email = new_email

    user.name = payload.name.strip() or user.name
    user.unn_group = payload.unn_group.strip()
    user.study_program = payload.study_program.strip() or user.study_program
    db.commit()
    db.refresh(user)
    return user


@router.post("/avatar", response_model=UserOut)
async def upload_avatar(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    allowed = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}
    ext = allowed.get(file.content_type or "")
    if not ext:
        raise HTTPException(status_code=400, detail="Поддерживаются только изображения (JPG, PNG, WEBP, GIF)")

    data = await file.read()
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Размер аватарки не должен превышать 5 МБ")

    # Verify real image magic bytes (prevents spoofed MIME / HTML/script upload)
    is_valid_magic = (
        data.startswith(b"\xff\xd8\xff")  # JPEG
        or data.startswith(b"\x89PNG\r\n\x1a\n")  # PNG
        or data.startswith(b"GIF87a")
        or data.startswith(b"GIF89a")
        or (data.startswith(b"RIFF") and data[8:12] == b"WEBP")
    )
    if not is_valid_magic:
        raise HTTPException(status_code=400, detail="Файл не является корректным изображением")

    os.makedirs(AVATARS_DIR, exist_ok=True)
    fname = f"user_{user.id}_{secrets.token_hex(6)}{ext}"
    full_path = os.path.join(AVATARS_DIR, fname)
    with open(full_path, "wb") as f:
        f.write(data)

    user.avatar_url = f"/api/auth/avatars/{fname}"
    db.commit()
    db.refresh(user)
    return user


@router.get("/avatars/{filename}")
def get_avatar(filename: str):
    safe = os.path.basename(filename)
    full_path = os.path.join(AVATARS_DIR, safe)
    if not os.path.isfile(full_path):
        raise HTTPException(status_code=404, detail="Аватар не найден")
    return FileResponse(full_path)
