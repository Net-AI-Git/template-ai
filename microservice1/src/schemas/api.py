from pydantic import BaseModel


class Request(BaseModel):
    content: str


class Response(BaseModel):
    content: str
