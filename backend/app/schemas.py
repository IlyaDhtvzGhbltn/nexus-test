from datetime import datetime

from pydantic import BaseModel, Field, field_validator, model_validator

from app.models import PermissionType, QuarantineStatus, RepoType


# --- Auth ---------------------------------------------------------------------

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --- Roles --------------------------------------------------------------------

class RoleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    permissions: list[PermissionType] = []


class RoleUpdate(BaseModel):
    permissions: list[PermissionType] | None = None


class RoleOut(BaseModel):
    id: int
    name: str
    permissions: list[PermissionType]


# --- Users --------------------------------------------------------------------

class UserCreate(BaseModel):
    login: str = Field(min_length=2, max_length=64)
    password: str = Field(min_length=4, max_length=128)
    is_superadmin: bool = False
    phone: str | None = Field(default=None, max_length=32)


class UserUpdate(BaseModel):
    password: str | None = Field(default=None, min_length=4, max_length=128)
    is_active: bool | None = None
    is_superadmin: bool | None = None
    phone: str | None = Field(default=None, max_length=32)


class UserOut(BaseModel):
    id: int
    login: str
    is_active: bool
    is_superadmin: bool
    created_at: datetime
    phone: str | None = None


class PasswordResetSend(BaseModel):
    login: str = Field(min_length=1, max_length=64)


class PasswordResetConfirm(BaseModel):
    login: str = Field(min_length=1, max_length=64)
    code: str = Field(min_length=1, max_length=16)
    new_password: str = Field(min_length=4, max_length=128)


# --- Назначение ролей на репозиторий --------------------------------------------

class AccessGrantCreate(BaseModel):
    user_id: int
    role_id: int


class GrantUserOut(BaseModel):
    id: int
    login: str


class AccessGrantOut(BaseModel):
    id: int
    user: GrantUserOut
    role: RoleOut


# --- Repositories ---------------------------------------------------------------

class RepositoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9._-]+$")
    type: RepoType
    upstream_url: str | None = None
    allow_overwrite: bool = False

    @model_validator(mode="after")
    def validate_upstream(self):
        if self.type in (RepoType.PROXY, RepoType.HYBRID) and not self.upstream_url:
            raise ValueError("upstream_url is required for proxy and hybrid repositories")
        if self.upstream_url is not None and not self.upstream_url.startswith(
            ("http://", "https://")
        ):
            raise ValueError("upstream_url must start with http:// or https://")
        return self


class RepositoryUpdate(BaseModel):
    upstream_url: str | None = None
    allow_overwrite: bool | None = None


class RepositoryOut(BaseModel):
    id: int
    name: str
    type: RepoType
    upstream_url: str | None
    allow_overwrite: bool
    created_at: datetime


# --- Аудит ----------------------------------------------------------------------

class DownloadLogOut(BaseModel):
    id: str
    user_login: str
    repository_name: str
    package_name: str
    package_version: str
    downloaded_at: datetime
    user_agent: str | None


class OperatorLogOut(BaseModel):
    id: str
    actor_login: str
    action: str
    target: str
    details: dict
    created_at: datetime


# --- Карантин ---------------------------------------------------------------------

class QuarantineStatusUpdate(BaseModel):
    status: QuarantineStatus

    @field_validator("status")
    @classmethod
    def no_manual_whitelist(cls, v: QuarantineStatus):
        if v == QuarantineStatus.WHITELISTED:
            raise ValueError("Use a whitelist rule to whitelist a version")
        return v


class SecurityVersionOut(BaseModel):
    id: int
    repository_name: str
    package_name: str
    version: str
    quarantine_status: QuarantineStatus
    size: int
    created_at: datetime
    last_scanned_at: datetime | None
    scan_findings: list[dict]


class WhitelistCreate(BaseModel):
    package_name: str = Field(min_length=1, max_length=214)
    version: str = Field(min_length=1, max_length=64)
    reason: str = Field(min_length=3)


class WhitelistOut(BaseModel):
    id: int
    package_name: str
    version: str
    reason: str
    created_by_login: str
    created_at: datetime


# --- Packages (npm) ---------------------------------------------------------------

class PackageVersionOut(BaseModel):
    id: int
    version: str
    description: str | None
    dependencies: dict[str, str]
    size: int
    shasum: str | None
    quarantine_status: QuarantineStatus
    created_at: datetime


class PackageOut(BaseModel):
    id: int
    name: str
    dist_tags: dict[str, str]
    versions: list[PackageVersionOut]
