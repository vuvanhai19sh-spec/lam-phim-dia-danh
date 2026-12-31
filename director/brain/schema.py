"""Data the brain exchanges. Unknown facts are written UNKNOWN, never guessed; unknown fields and values are refused."""
from __future__ import annotations
from enum import Enum
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

VERSION = "1.0"
UNKNOWN = "UNKNOWN"


class E(str, Enum):
    def __str__(self): return self.value


class ShotType(E): WIDE = "WIDE"; MEDIUM = "MEDIUM"; CLOSE = "CLOSE"; TIMELAPSE = "TIMELAPSE"
class Side(E): FRONT = "FRONT"; BACK = "BACK"; LEFT = "LEFT"; RIGHT = "RIGHT"; TOP = "TOP"; LOW = "LOW"; UNKNOWN = "UNKNOWN"
class Height(E): AERIAL = "AERIAL"; ELEVATED = "ELEVATED"; EYE = "EYE"; GROUND = "GROUND"; UNKNOWN = "UNKNOWN"
class Motion(E):
    PUSH_IN = "PUSH_IN"; PULL_OUT = "PULL_OUT"; PAN_LEFT = "PAN_LEFT"; PAN_RIGHT = "PAN_RIGHT"; TILT = "TILT"; ZOOM_IN = "ZOOM_IN"; ZOOM_OUT = "ZOOM_OUT"
    TRACKING = "TRACKING"; ORBIT = "ORBIT"; STATIC = "STATIC"; UNKNOWN = "UNKNOWN"
class Coverage(E): CONTEXT = "CONTEXT"; SUBJECT = "SUBJECT"; DETAIL = "DETAIL"; HUMAN_ACTION = "HUMAN_ACTION"
class Purpose(E):
    ESTABLISH = "ESTABLISH"; SHOW_SUBJECT = "SHOW_SUBJECT"; PROVE_DETAIL = "PROVE_DETAIL"; SHOW_ACTION = "SHOW_ACTION"; COMPARE = "COMPARE"; TRANSITION = "TRANSITION"; EMOTION = "EMOTION"; PAYOFF = "PAYOFF"
class Time(E): DAWN = "DAWN"; DAY = "DAY"; SUNSET = "SUNSET"; NIGHT = "NIGHT"; INDOOR = "INDOOR"; UNKNOWN = "UNKNOWN"
class Material(E): REAL = "REAL"; RECONSTRUCTION_3D = "RECONSTRUCTION_3D"; GRAPHIC = "GRAPHIC"


class Base(BaseModel): model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Line(Base):
    line_id: str
    text: str = Field(min_length=3)
    part: str
    translation: str = ""
    place: str = ""      # the one physical place the line speaks of; read by film-qc/scripts/frame.py


class Script(Base):
    schema_version: Literal["1.0"] = VERSION
    project_id: str
    title: str
    lines: list[Line] = Field(min_length=1)

    @field_validator("lines")
    @classmethod
    def unique(cls, v):
        ids = [x.line_id for x in v]
        if len(ids) != len(set(ids)): raise ValueError("line_id must be unique")
        return v


class Thought(Base):
    """What one sentence asks of the picture, written before any footage is looked for."""
    line_id: str
    subject: str = Field(min_length=2)
    action: str = Field(min_length=2)
    location: str = Field(min_length=2)
    time_of_day: Time = Time.UNKNOWN
    meaning: str = Field(min_length=12, description="what the viewer should understand or feel, not a repeat of the sentence")
    must_see: list[str] = Field(min_length=1, max_length=5)
    avoid: list[str] = Field(default_factory=list, description="tempting but wrong pictures")
    names_detail: bool = Field(default=False, description="the sentence points at a small thing, so a close picture is needed")


class Shot(Base):
    shot_id: str
    line_id: str
    shows: int = Field(ge=1, description="which must_see item of the line this shot answers, counted from 1")
    subject: str = Field(min_length=2)
    action: str = Field(min_length=2)
    shot_type: ShotType
    side: Side
    height: Height
    motion: Motion
    coverage: Coverage
    purpose: Purpose
    why: str = Field(min_length=12)
    time_of_day: Time = Time.UNKNOWN
    material: Material = Material.REAL
    label: str = ""
    search_terms: list[str] = Field(default_factory=list)
    repeat_reason: str = ""

    @model_validator(mode="after")
    def rebuilt_is_labelled(self):
        if self.material == Material.RECONSTRUCTION_3D and not self.label: raise ValueError(f"{self.shot_id}: a 3D reconstruction needs an on-screen label")
        return self


class Rights(Base):
    owner: str = UNKNOWN
    license: str = UNKNOWN
    license_url: str = ""
    commercial_use: Optional[bool] = None
    edit_rights: Optional[bool] = None
    evidence: str = ""

    @property
    def status(self): return "REJECTED" if self.commercial_use is False or self.edit_rights is False else "VERIFIED" if self.commercial_use and self.edit_rights and self.evidence and self.license != UNKNOWN else "HOLD"


class Clip(Base):
    """A real picture chosen for a shot. in_s/out_s are seconds in the source."""
    clip_id: str
    shot_id: str
    line_id: str
    url: str
    subject: str
    action: str = UNKNOWN
    shot_type: ShotType
    side: Side = Side.UNKNOWN
    height: Height = Height.UNKNOWN
    motion: Motion = Motion.UNKNOWN
    coverage: Coverage
    time_of_day: Time = Time.UNKNOWN
    in_s: float = Field(ge=0)
    out_s: float
    screen_s: float = Field(gt=0)
    location_status: Literal["CONFIRMED", "TAG_ONLY", "UNKNOWN"] = "UNKNOWN"
    location_evidence: str = ""
    watermark: Optional[bool] = None
    rights: Rights = Field(default_factory=Rights)
    label_source: Literal["VIEWED", "MEASURED", "MODEL"] = "VIEWED"
    quality_score: Optional[float] = Field(default=None, ge=0, le=10)
    repeat_reason: str = ""

    @model_validator(mode="after")
    def forward(self):
        if self.out_s <= self.in_s: raise ValueError(f"{self.clip_id}: out_s must be after in_s")
        return self


class Profile(Base):
    """Per channel. Numbers are reference points of the owner, so they only warn."""
    name: str
    shot_seconds: tuple[float, float]
    max_aerial_share: float
    min_close_share: float
    opening_aerial_only: bool = False
    allow_3d: bool
    block_watermark: bool
    end_hold_s: float
    voice_db: float = -10
    music_db: tuple[float, float] = (-50, -30)
