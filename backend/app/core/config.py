from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "NSA Connect API"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = False
    LOG_LEVEL: str = Field(
        default="INFO",
        description="Root log level; app.security stays at INFO regardless",
    )

    DATABASE_URL: str = Field(
        default="postgresql://postgres:postgres@localhost:5433/nsa_connect",
        description="PostgreSQL connection string",
    )
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection string",
    )

    SECRET_KEY: str = Field(
        default="dev-only-secret-change-me-before-production-deploy",
        description="Secret key for signing JWT tokens",
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 14
    WS_TICKET_EXPIRE_SECONDS: int = Field(
        default=120,
        description="TTL for short-lived WebSocket auth tickets",
    )
    WS_AUTH_TIMEOUT_SECONDS: float = Field(
        default=5,
        description="Seconds a WebSocket may stay open before the auth message",
    )
    WS_MAX_PENDING_CONNECTIONS: int = Field(
        default=32,
        description="Sockets waiting for the first auth message",
    )
    WS_MAX_CONNECTIONS_PER_USER: int = Field(
        default=8,
        description="Authenticated notification and discussion sockets per member",
    )
    WS_MAX_TOTAL_CONNECTIONS: int = Field(
        default=500,
        description="Authenticated and pending WebSocket sockets for this process",
    )

    RATE_LIMIT_STORAGE_URI: str = Field(
        default="",
        description="Redis URI for rate limits; defaults to REDIS_URL when empty",
    )
    RATE_LIMIT_TRUST_PROXY_HEADERS: bool = Field(
        default=False,
        description=(
            "Trust X-Forwarded-For for client IP only behind a trusted reverse proxy"
        ),
    )
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_LOGIN_IP_MAX: int = 10
    RATE_LIMIT_LOGIN_IP_WINDOW_SECONDS: int = 60
    RATE_LIMIT_LOGIN_ACCOUNT_FAILURES_MAX: int = 10
    RATE_LIMIT_LOGIN_ACCOUNT_FAILURES_WINDOW_SECONDS: int = 900
    RATE_LIMIT_REGISTER_IP_MAX: int = 5
    RATE_LIMIT_REGISTER_IP_WINDOW_SECONDS: int = 3600
    RATE_LIMIT_CHANGE_PASSWORD_MAX: int = 5
    RATE_LIMIT_CHANGE_PASSWORD_WINDOW_SECONDS: int = 900
    RATE_LIMIT_GUEST_CHECKIN_EVENT_IP_MAX: int = 5
    RATE_LIMIT_GUEST_CHECKIN_EVENT_IP_WINDOW_SECONDS: int = 3600
    RATE_LIMIT_GUEST_CHECKIN_GLOBAL_IP_MAX: int = 30
    RATE_LIMIT_GUEST_CHECKIN_GLOBAL_IP_WINDOW_SECONDS: int = 60
    RATE_LIMIT_GLOBAL_MAX: int = Field(
        default=300,
        description=(
            "Max API requests per window per authenticated user (or IP). "
            "Sized for SPA page loads with parallel fetches and inbox polling; "
            "stricter limits still apply to auth and other sensitive endpoints."
        ),
    )
    RATE_LIMIT_GLOBAL_WINDOW_SECONDS: int = 60
    RATE_LIMIT_PASSWORD_RESET_EMAIL_MAX: int = 3
    RATE_LIMIT_PASSWORD_RESET_EMAIL_WINDOW_SECONDS: int = 3600
    RATE_LIMIT_PASSWORD_RESET_IP_MAX: int = 10
    RATE_LIMIT_PASSWORD_RESET_IP_WINDOW_SECONDS: int = 3600
    RATE_LIMIT_TOKEN_CONFIRM_IP_MAX: int = Field(
        default=20,
        description=(
            "Max password-reset / email-verification confirm attempts per IP per hour"
        ),
    )
    RATE_LIMIT_TOKEN_CONFIRM_IP_WINDOW_SECONDS: int = 3600
    RATE_LIMIT_REFRESH_IP_MAX: int = Field(
        default=60,
        description=(
            "Max token refreshes per IP per minute; sized for shared campus NAT"
        ),
    )
    RATE_LIMIT_REFRESH_IP_WINDOW_SECONDS: int = 60
    RATE_LIMIT_RECEIPT_SCAN_MAX: int = 10
    RATE_LIMIT_RECEIPT_SCAN_WINDOW_SECONDS: int = 3600
    RATE_LIMIT_DISCUSSION_MESSAGE_MAX: int = 40
    RATE_LIMIT_DISCUSSION_MESSAGE_WINDOW_SECONDS: int = 60
    RATE_LIMIT_DISCUSSION_DM_MAX: int = 20
    RATE_LIMIT_DISCUSSION_DM_WINDOW_SECONDS: int = 60
    RATE_LIMIT_AI_USER_MAX: int = Field(
        default=30,
        description="Max AI API calls per member per window (chat + board AI tools)",
    )
    RATE_LIMIT_AI_USER_WINDOW_SECONDS: int = 3600
    RATE_LIMIT_AI_USER_DAILY_MAX: int = Field(
        default=100,
        description="Max AI API calls per member per rolling day",
    )
    RATE_LIMIT_AI_USER_DAILY_WINDOW_SECONDS: int = 86400

    MAX_REQUEST_BODY_BYTES: int = Field(
        default=35 * 1024 * 1024,
        description="Reject requests whose Content-Length exceeds this (0 disables)",
    )
    HSTS_ENABLED: bool = Field(
        default=True,
        description="Send Strict-Transport-Security when the request is HTTPS",
    )
    HSTS_HEADER_VALUE: str = Field(
        default="max-age=31536000; includeSubDomains",
        description="Value for Strict-Transport-Security when HSTS is applied",
    )

    PASSWORD_RESET_EXPIRE_MINUTES: int = 45
    EMAIL_VERIFICATION_EXPIRE_MINUTES: int = Field(
        default=60,
        description="How long email verification links remain valid",
    )

    DEFAULT_UNIVERSITY_SLUG: str = "semo"
    DEFAULT_UNIVERSITY_NAME: str = "Southeast Missouri State University"
    DEFAULT_UNIVERSITY_EMAIL_DOMAIN: str = "semo.edu"
    DEFAULT_ORGANIZATION_SLUG: str = "nsa"
    DEFAULT_ORGANIZATION_NAME: str = "Nepalese Student Association"
    DEFAULT_EVENT_TIMEZONE: str = Field(
        default="America/Chicago",
        description=(
            "IANA timezone used to present event times when an organization "
            "has not set its own. Stored event timestamps stay UTC."
        ),
    )

    ORG_OWNER_EMAILS: str = Field(
        default="",
        description=(
            "Comma-separated emails allowed to register/login as the chapter "
            "org owner (e.g. nsa.connect@gmail.com). When set, empty-org "
            "bootstrap only promotes these emails — SEMO students stay pending."
        ),
    )

    EMAIL_ENABLED: bool = False
    FRONTEND_URL: str = Field(
        default="http://localhost:5173",
        description="Public URL of the NSA Connect web app for links in emails",
    )
    RESEND_API_KEY: str = Field(
        default="",
        description="Resend API key for all outbound email",
    )
    RESEND_FROM_EMAIL: str = Field(
        default="NSA Connect <onboarding@resend.dev>",
        description="From address for all Resend outbound email",
    )
    EMAIL_TEST_OVERRIDE_RECIPIENT: str = Field(
        default="",
        description=(
            "When set, all Resend notification emails are delivered to this address "
            "instead of the real recipient (dev/testing only). "
            "Leave unset in production."
        ),
    )
    SKIP_EMAIL_VERIFICATION: bool = Field(
        default=False,
        description=(
            "Local/dev only: mark new registrations verified without an inbox click. "
            "Ignored when ENVIRONMENT=production."
        ),
    )

    PREP_TASK_DUE_SOON_DAYS: int = Field(
        default=3,
        description="Days ahead to scan for incomplete prep tasks due soon",
    )

    CLOUDINARY_CLOUD_NAME: str = Field(
        default="",
        description="Cloudinary cloud name for receipt uploads",
    )
    CLOUDINARY_API_KEY: str = Field(
        default="",
        description="Cloudinary API key for receipt uploads",
    )
    CLOUDINARY_API_SECRET: str = Field(
        default="",
        description="Cloudinary API secret for receipt uploads",
    )
    CLOUDINARY_RECEIPTS_FOLDER: str = Field(
        default="nsa-connect/finance-receipts",
        description="Cloudinary folder for uploaded finance receipts",
    )
    CLOUDINARY_EVENT_PHOTOS_FOLDER: str = Field(
        default="nsa-connect/event-photos",
        description="Cloudinary folder for event photo archive uploads",
    )
    CLOUDINARY_MEMBER_DOCUMENTS_FOLDER: str = Field(
        default="nsa-connect/member-documents",
        description="Cloudinary folder for member document uploads",
    )
    CLOUDINARY_SIGNED_URL_TTL_SECONDS: int = Field(
        default=3600,
        ge=60,
        le=86400,
        description=(
            "Reserved. Signed receipt and document URLs do not expire yet, "
            "because expiring Cloudinary tokens need an account token key"
        ),
    )
    CLOUDINARY_MEMBER_AVATARS_FOLDER: str = Field(
        default="nsa-connect/member-avatars",
        description="Cloudinary folder for member profile avatars",
    )
    CLOUDINARY_GROUP_AVATARS_FOLDER: str = Field(
        default="nsa-connect/group-avatars",
        description="Cloudinary folder for group discussion avatars",
    )
    DEV_UPLOAD_BASE_URL: str = Field(
        default="http://127.0.0.1:8000",
        description=(
            "Base URL for resolving local dev upload paths during server-side fetches"
        ),
    )

    AI_ENABLED: bool = False
    ANTHROPIC_API_KEY: str = Field(
        default="",
        description="Anthropic API key for AI features",
    )
    ANTHROPIC_MODEL: str = Field(
        default="claude-sonnet-4-20250514",
        description="Default Anthropic model for app-wide AI calls",
    )

    CONSTITUTION_CHUNK_SIZE_TOKENS: int = Field(
        default=800,
        ge=1,
        description="Target token count per constitution chunk for retrieval",
    )
    CONSTITUTION_CHUNK_OVERLAP_TOKENS: int = Field(
        default=200,
        ge=0,
        description="Token overlap between adjacent constitution chunks",
    )

    OPENAI_API_KEY: str = Field(
        default="",
        description="OpenAI API key for constitution embedding generation",
    )
    EMBEDDING_MODEL: str = Field(
        default="text-embedding-3-small",
        description="OpenAI embedding model for pgvector storage",
    )
    OPENAI_VISION_MODEL: str = Field(
        default="gpt-4o-mini",
        description="OpenAI vision model for finance receipt scanning",
    )
    CONSTITUTION_SEARCH_DEFAULT_LIMIT: int = Field(
        default=5,
        ge=1,
        le=20,
        description=(
            "Default number of constitution chunks returned for semantic search"
        ),
    )
    AI_CHAT_RAG_CHUNK_LIMIT: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Constitution chunks injected into AI chat RAG context",
    )
    AI_CHAT_RAG_MIN_SIMILARITY: float = Field(
        default=0.45,
        ge=0.0,
        le=1.0,
        description=(
            "Minimum cosine similarity for a retrieved chunk to enter the chat "
            "prompt or source cards. 1 is the same direction and 0 is orthogonal. "
            "pgvector cosine distance is converted with max(0, 1 - distance)."
        ),
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def _trust_proxy_headers_in_production(self) -> "Settings":
        """Managed platforms always front the app, so the peer IP is the edge.

        Left at the insecure-by-default ``False``, every production request
        buckets under one proxy address and per-IP limits collapse into a single
        shared bucket. An explicit env value always wins.
        """
        if (
            self.ENVIRONMENT == "production"
            and "RATE_LIMIT_TRUST_PROXY_HEADERS" not in self.model_fields_set
        ):
            self.RATE_LIMIT_TRUST_PROXY_HEADERS = True
        return self

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"

    @property
    def org_owner_email_set(self) -> frozenset[str]:
        return frozenset(
            email.strip().lower()
            for email in self.ORG_OWNER_EMAILS.split(",")
            if email.strip()
        )

    @property
    def email_verification_required(self) -> bool:
        if self.ENVIRONMENT == "production":
            return True
        return not self.SKIP_EMAIL_VERIFICATION

    @property
    def rate_limit_storage_uri(self) -> str:
        return self.RATE_LIMIT_STORAGE_URI or self.REDIS_URL


@lru_cache
def get_settings() -> Settings:
    return Settings()


def get_frontend_url() -> str:
    """Return FRONTEND_URL, preferring live process env then a fresh Settings read.

    Avoids stale values from the module-level cached `settings` object when
    backend/.env changes on disk (Docker volume mount) without a process restart.
    """
    import os

    from_env = os.environ.get("FRONTEND_URL", "").strip()
    if from_env:
        return from_env.rstrip("/")
    return Settings().FRONTEND_URL.rstrip("/")


def docs_enabled(app_settings: Settings | None = None) -> bool:
    """OpenAPI/Swagger are local/staging only."""
    current = app_settings if app_settings is not None else settings
    return current.ENVIRONMENT != "production"


def cors_allow_origins(app_settings: Settings | None = None) -> list[str]:
    """Browser origins allowed to call the API (FRONTEND_URL plus local Vite)."""
    current = app_settings if app_settings is not None else settings
    origins: list[str] = []
    frontend = (
        current.FRONTEND_URL.strip().rstrip("/")
        if app_settings is not None
        else get_frontend_url()
    )
    if frontend.startswith("http://") or frontend.startswith("https://"):
        origins.append(frontend)
    if current.ENVIRONMENT != "production":
        for extra in ("http://localhost:5173", "http://127.0.0.1:5173"):
            if extra not in origins:
                origins.append(extra)
    return origins


settings = get_settings()
