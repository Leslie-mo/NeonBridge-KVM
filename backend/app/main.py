from pathlib import Path
import asyncio

from fastapi import Depends, FastAPI, Form, HTTPException, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .ai.monitor import AIMonitor
from .approval import ApprovalStore
from .audit import AuditLog
from .auth import AuthManager
from .client_tracker import ClientTracker
from .config import settings
from .hid.virtual_hid import VirtualHID
from .notifications.base import NotificationRateLimiter
from .notifications.discord import DiscordWebhookNotificationProvider
from .notifications.email import EmailNotificationProvider
from .notifications.mock import MockNotificationProvider
from .notifications.sms import SmsWebhookNotificationProvider
from .notifications.telegram import TelegramNotificationProvider
from .notifications.webhook import WebhookNotificationProvider
from .notifications.wechat import WeChatWebhookNotificationProvider
from .simulator.virtual_screen import VirtualScreen
from .video import BOUNDARY, VideoService
from .websocket_input import KVMInput


app = FastAPI(title="NeonBridge KVM", version="0.1.0")

ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend"
app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

audit = AuditLog(settings)
auth = AuthManager(settings)
screen = VirtualScreen()
virtual_hid = VirtualHID()
kvm_input = KVMInput(settings, audit, virtual_hid)
approvals = ApprovalStore(audit, kvm_input)
video = VideoService(settings, screen)
rate_limiter = NotificationRateLimiter(settings)
client_tracker = ClientTracker()
background_task: asyncio.Task | None = None


def build_notifier():
    if settings.notification_provider == "webhook":
        return WebhookNotificationProvider(settings.webhook_url)
    if settings.notification_provider == "discord":
        return DiscordWebhookNotificationProvider(settings.discord_webhook_url)
    if settings.notification_provider == "wechat":
        return WeChatWebhookNotificationProvider(settings.wechat_webhook_url)
    if settings.notification_provider == "sms":
        return SmsWebhookNotificationProvider(settings.sms_webhook_url, settings.sms_to)
    if settings.notification_provider == "telegram":
        return TelegramNotificationProvider(settings.telegram_bot_token, settings.telegram_chat_id)
    if settings.notification_provider == "email":
        return EmailNotificationProvider(
            settings.smtp_host,
            settings.smtp_port,
            settings.smtp_username,
            settings.smtp_password,
            settings.smtp_to,
        )
    return MockNotificationProvider()


notifier = build_notifier()
ai_monitor = AIMonitor(settings, audit, approvals, notifier, rate_limiter)


async def background_monitor_loop():
    interval = max(30, settings.ai_monitor_interval_seconds)
    while True:
        try:
            await ai_monitor.background_tick(screen.state(), client_tracker.count())
        except Exception as exc:
            audit.record("ai_background_error", {"error": str(exc)})
        await asyncio.sleep(interval)


@app.on_event("startup")
async def startup_event():
    global background_task
    if settings.ai_background_monitor_enabled:
        background_task = asyncio.create_task(background_monitor_loop())
        audit.record("ai_background_started", {"interval_seconds": max(30, settings.ai_monitor_interval_seconds)})


@app.on_event("shutdown")
async def shutdown_event():
    if background_task:
        background_task.cancel()


def current_user(request: Request) -> str:
    return auth.require_user(request)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    if not auth.read_session(request.cookies.get("session")):
        return RedirectResponse("/login", status_code=303)
    return (FRONTEND / "index.html").read_text(encoding="utf-8")


@app.get("/login", response_class=HTMLResponse)
async def login_page():
    return """
    <!doctype html>
    <html><head><title>Login - NeonBridge KVM</title><link rel="stylesheet" href="/static/style.css"></head>
    <body class="login-page">
      <form class="login-card" action="/login" method="post">
        <h1>NeonBridge KVM</h1>
        <label>Username<input name="username" autocomplete="username" required></label>
        <label>Password<input name="password" type="password" autocomplete="current-password" required></label>
        <button type="submit">Login</button>
        <p class="muted">Default local development password is admin when APP_PASSWORD_HASH is empty.</p>
      </form>
    </body></html>
    """


@app.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    ip = request.client.host if request.client else "unknown"
    auth.check_bruteforce(ip)
    if username != settings.app_username or not auth.verify_password(password):
        auth.record_failure(ip)
        audit.record("login_failed", {"username": username}, "anonymous")
        raise HTTPException(status_code=401, detail="Invalid username or password")
    auth.clear_failures(ip)
    token = auth.create_session(username)
    response = RedirectResponse("/", status_code=303)
    response.set_cookie("session", token, httponly=True, samesite="lax", secure=False)
    audit.record("login_success", {"username": username}, username)
    return response


@app.post("/logout")
async def logout(user: str = Depends(current_user)):
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie("session")
    audit.record("logout", {}, user)
    return response


@app.get("/health")
async def health():
    return {"ok": True, "mode": settings.app_mode}


@app.get("/video.mjpg")
async def video_mjpg(user: str = Depends(current_user)):
    async def stream():
        async for frame in video.frames():
            yield (
                f"--{BOUNDARY}\r\nContent-Type: image/jpeg\r\nContent-Length: {len(frame)}\r\n\r\n".encode()
                + frame
                + b"\r\n"
            )

    return StreamingResponse(stream(), media_type=f"multipart/x-mixed-replace; boundary={BOUNDARY}")


@app.websocket("/ws/input")
async def ws_input(websocket: WebSocket):
    username = auth.read_session(websocket.cookies.get("session"))
    if not username:
        await websocket.close(code=1008)
        return
    await websocket.accept()
    client_tracker.connect()
    audit.record("websocket_connect", {"active_clients": client_tracker.count()}, username)
    try:
        while True:
            event = await websocket.receive_json()
            command = event.get("command")
            if command == "input_lock":
                await websocket.send_json(kvm_input.set_input_lock(bool(event.get("locked")), username))
            elif command == "emergency_stop":
                await websocket.send_json(kvm_input.emergency_stop(username))
            elif command == "reset_emergency_stop":
                await websocket.send_json(kvm_input.reset_emergency_stop(username))
            else:
                result = kvm_input.execute_event(event, username)
                await websocket.send_json({"ok": True, "result": result})
    except WebSocketDisconnect:
        audit.record("websocket_disconnect", {}, username)
    except Exception as exc:
        await websocket.send_json({"ok": False, "error": str(exc)})
    finally:
        client_tracker.disconnect()


@app.get("/api/mode")
async def api_mode(user: str = Depends(current_user)):
    return {"mode": settings.app_mode, "active_clients": client_tracker.count(), **kvm_input.status()}


@app.get("/api/audit")
async def api_audit(user: str = Depends(current_user)):
    return {"events": audit.list()}


@app.get("/api/ai/status")
async def api_ai_status(user: str = Depends(current_user)):
    return {**ai_monitor.status(), "active_clients": client_tracker.count()}


@app.post("/api/ai/analyze-now")
async def api_ai_analyze(user: str = Depends(current_user)):
    return await ai_monitor.analyze_now(screen.state())


@app.post("/api/ai/enable")
async def api_ai_enable(user: str = Depends(current_user)):
    ai_monitor.enabled = True
    audit.record("ai_enabled", {}, user)
    return ai_monitor.status()


@app.post("/api/ai/disable")
async def api_ai_disable(user: str = Depends(current_user)):
    ai_monitor.enabled = False
    audit.record("ai_disabled", {}, user)
    return ai_monitor.status()


@app.get("/api/approvals")
async def api_approvals(user: str = Depends(current_user)):
    return {"tasks": approvals.list()}


def approval_response(task_id: str, action, user: str):
    try:
        return action(task_id, user)
    except KeyError:
        raise HTTPException(status_code=404, detail="Approval task not found")
    except PermissionError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=423, detail=str(exc))


@app.post("/api/approvals/{task_id}/approve")
async def api_approval_approve(task_id: str, user: str = Depends(current_user)):
    return approval_response(task_id, approvals.approve, user)


@app.post("/api/approvals/{task_id}/reject")
async def api_approval_reject(task_id: str, user: str = Depends(current_user)):
    return approval_response(task_id, approvals.reject, user)


@app.post("/api/approvals/{task_id}/dry-run")
async def api_approval_dry_run(task_id: str, user: str = Depends(current_user)):
    return approval_response(task_id, approvals.dry_run, user)


@app.post("/api/approvals/{task_id}/execute")
async def api_approval_execute(task_id: str, user: str = Depends(current_user)):
    return approval_response(task_id, approvals.execute, user)


@app.get("/api/notifications")
async def api_notifications(user: str = Depends(current_user)):
    messages = getattr(notifier, "messages", [])
    return {"enabled": settings.notifications_enabled, "provider": settings.notification_provider, "messages": list(reversed(messages))}


@app.post("/api/notifications/test")
async def api_notifications_test(user: str = Depends(current_user)):
    message = {
        "status": "test",
        "summary": "Test notification from NeonBridge KVM",
        "risk_level": "low",
        "proposed_action": "No action",
        "approval_link": settings.public_base_url,
    }
    if not rate_limiter.allow():
        raise HTTPException(status_code=429, detail="Notification rate limit reached")
    result = await notifier.send(message)
    audit.record("notification_test", {"provider": settings.notification_provider}, user)
    return result


@app.get("/api/simulator/state")
async def api_sim_state(user: str = Depends(current_user)):
    return screen.state()


@app.post("/api/simulator/scenario")
async def api_sim_scenario(payload: dict, user: str = Depends(current_user)):
    if settings.app_mode != "simulation":
        raise HTTPException(status_code=404, detail="Simulator is only available in simulation mode")
    try:
        state = screen.set_scenario(payload.get("scenario", ""))
    except ValueError:
        raise HTTPException(status_code=400, detail="Unknown scenario")
    audit.record("simulator_scenario", {"scenario": state["scenario"]}, user)
    return state


@app.post("/api/simulator/reset")
async def api_sim_reset(user: str = Depends(current_user)):
    virtual_hid.clear()
    state = screen.reset()
    audit.record("simulator_reset", {}, user)
    return state


@app.get("/api/simulator/virtual-hid-log")
async def api_sim_hid_log(user: str = Depends(current_user)):
    return {"events": virtual_hid.list()}


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)
    return Response(str(exc.detail), status_code=exc.status_code)
