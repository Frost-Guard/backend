import httpx
from fastapi import APIRouter, Depends, HTTPException
from datetime import date, datetime, timedelta, timezone
from app.db import supabase
from app.routes.auth import get_current_user

router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get("")
def get_weather(preview:str | None =None, user=Depends(get_current_user)):
    res = supabase.table("profiles").select("city").eq("id", user.id).execute()
    city = res.data[0]["city"] if res.data else None
    if not city:
        raise HTTPException(400, "Add your city in Profile")

    try:
        geo = httpx.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=10,
        )
        geo.raise_for_status()
        places = geo.json().get("results")
        if not places:
            raise HTTPException(404, "City not found")

        forecast = httpx.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": places[0]["latitude"],
                "longitude": places[0]["longitude"],
                "current": "temperature_2m,apparent_temperature,relative_humidity_2m",
            },
            timeout=10,
        )
        forecast.raise_for_status()
        now = forecast.json()["current"]
    except httpx.HTTPError as e:
        print("Weather error:", e)
        raise HTTPException(502, "Could not load weather")
    if preview == "cold":
        now = {"temperature_2m": 12, "apparent_temperature": 10, "relative_humidity_2m": 25}
    feels = now["apparent_temperature"]
    cold = feels <= 18 

    if cold:
        msg = "It's cold. Wear gloves and avoid touching cold things."
    elif now["relative_humidity_2m"] < 40:
        msg = "The air is dry. Drink water and moisturise your skin."
    else:
        msg = "No cold or dry-air warning right now."
        since = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
    log = (
        supabase.table("symptom_logs").select("symptoms").eq("user_id", user.id)
        .gte("logged_at", since).order("logged_at", desc=True).limit(1).execute()
    )
    cycle = (
        supabase.table("chemo_cycles").select("drug_plan").eq("user_id", user.id)
        .lte("started_on", date.today().isoformat())
        .order("started_on", desc=True).limit(1).execute()
    )
    symptoms = (log.data[0]["symptoms"] or []) if log.data else []
    drug = cycle.data[0]["drug_plan"].lower() if cycle.data else ""

    tips = []
    if "numbness" in symptoms or "oxaliplatin" in drug:
        tips.append("Wear gloves for cold items and avoid cold drinks if they hurt.")
    if "chills" in symptoms:
        tips.append("You recently logged chills. Take your temperature.")
    if cold:
        tips.append("Dress in warm layers.")
    if now["relative_humidity_2m"] < 40:
        tips.append("Use moisturiser and lip balm.")

    return {
        "city": places[0]["name"],
        "temp_c": now["temperature_2m"],
        "feels_like_c": feels,
        "is_cold_alert": cold,
        "banner_msg": msg,
        "tips": tips,
        "is_preview": preview == "cold",

    }