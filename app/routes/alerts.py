import os
from datetime import datetime, timedelta, timezone

from html import escape
import resend

from app.db import supabase


def send_caregiver_alert(log_id: str, user_id: str, email: str, name: str):
    status, error = "sent", None
    table = supabase.table("alert_notifications")
    since = (datetime.now(timezone.utc) - timedelta(hours=3)).isoformat()

    try:
        recent = (
            table.select("log_id").eq("user_id", user_id).eq("status", "sent")
            .gte("created_at", since).limit(1).execute()
        )
        if recent.data:
            status, error = "skipped", "Already alerted recently"
    except Exception as e:
        print("Cooldown check failed:", e)

    if status == "sent":
        try:
            resend.api_key = os.getenv("RESEND_API_KEY")
            safe_name = escape(name)
            html = f"""
            <div style="font-family:Arial,sans-serif;max-width:480px;margin:auto;border:1px solid #e2e8f0;border-radius:12px;overflow:hidden">
              <div style="background:#0f766e;color:#fff;padding:16px 24px;font-size:20px;font-weight:bold">FrostGuard</div>
              <div style="padding:24px;color:#0f172a">
                <p style="background:#fef2f2;color:#b91c1c;padding:12px;border-radius:8px;font-weight:bold">Urgent check-in</p>
                <p><b>{safe_name}</b> logged a check-in that needs urgent attention.</p>
                <p><b>What to do now:</b></p>
                <ol>
                  <li>Call {safe_name}.</li>
                  <li>Help them contact their care team or get to a hospital.</li>
                </ol>
                <p style="font-size:12px;color:#64748b">You're listed as their caregiver. Please don't reply to this email.</p>
              </div>
            </div>
            """
            resend.Emails.send({
                "from": "FrostGuard <noreply@jenissi.me>",
                "to": [email],
                "subject": f"Urgent: please check on {name}",
                "html": html,
                "text": f"{name} logged a check-in that needs urgent attention. Call them now and help them reach their care team or a hospital.",
            })
        except Exception as e:
            status, error = "failed", str(e)

    supabase.table("alert_notifications").insert({
        "log_id": log_id, "user_id": user_id, "sent_to": email,
        "status": status, "error": error,
    }).execute()