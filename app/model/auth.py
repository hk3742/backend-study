from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr, field_validator

from app.model.users import UserCreate

class Signup(UserCreate):
    password: SecretStr = Field(min_length=12, max_length=256)


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: SecretStr = Field(min_length=1, max_length=256)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()
