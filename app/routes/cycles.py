from fastapi import APIRouter, HTTPException, Depends
from app.db import supabase as db
from app.routes.auth import get_current_user
from app.schemas.schema import CycleCreateRequest

router = APIRouter(prefix="/cycles", tags=["Cycles"])

@router.post("", status_code=201)
def create_cycle(data:CycleCreateRequest, user=Depends(get_current_user)):
    payload = data.model_dump(mode="json")
    payload["user_id"] = user.id
    try: 
        res= db.table("chemo_cycles").insert(payload).execute()
    except:
        raise HTTPException(500, "Could not save cycle")
    if not res.data:
        raise HTTPException(500, "Couldnt find data")
    return res.data[0]

@router.get("", status_code=200)
def list_cycles(user=Depends(get_current_user)):
    try:
        res= db.table("chemo_cycles").select("*").eq("user_id", user.id).order("started_on", desc=True).execute()
    except:
        raise HTTPException(500, "Could not list cycles")
    return res.data