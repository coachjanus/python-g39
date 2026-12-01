# 
from pydantic import BaseModel, Field

class AuthSchema(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=6, max_length=256)