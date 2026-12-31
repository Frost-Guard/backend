from pydantic import BaseModel, Field
from datetime import date


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    user_id: str
    email: str
    name: str | None = None
    access_token: str | None = None


class ProfileUpdateRequest(BaseModel):
    name: str | None = None
    clinic_phone: str | None = None
    caregiver_name: str | None = None
    caregiver_email: str | None = None
    fever_limit_c: float | None = None
    city: str | None = None


class VoiceParseRequest(BaseModel):
    text: str


class VoiceDraftResponse(BaseModel):
    temp_c: float | None = None
    symptoms: list[str] = []
    red_flags: list[str] = []
    source: str = "fallback"


class LogCreateRequest(BaseModel):
    cycle_id: str | None = None
    voice_text: str | None = None
    temp_c: float | None = None
    symptoms: list[str] = []
    red_flags: list[str] = []
    energy: int | None = None
    pain: int | None = None
    note: str | None = None
    weather: dict = {}


class LogResponse(LogCreateRequest):
    id: str
    user_id: str
    status: str
    alert_msg: str
    logged_at: str | None = None

class CycleCreateRequest(BaseModel):
    cycle_num: int = Field(gt=0)
    drug_plan: str
    started_on: date
    notes: str | None = None