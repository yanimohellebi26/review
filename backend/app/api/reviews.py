from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class Avis(BaseModel):
    texte: str

@router.post("/avis/")
def recevoir_avis(avis: Avis):
    pass
