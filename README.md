# NeonBridge KVM

Authorized remote hardware KVM bridge for computers you own or are explicitly allowed to manage. A Raspberry Pi connects to the target laptop as an HDMI capture device and USB HID keyboard/mouse, while operators use an authenticated browser dashboard.

This project does not install an agent on the target laptop. It does not implement stealth, persistence, credential theft, keylogging, security bypass, hidden control, or AV/EDR evasion. AI suggestions require human approval by default, and typed private content is redacted from logs.

## Features

- FastAPI backend with login, secure session cookie, basic brute-force protection, audit logs, and WebSocket input.
- Local `APP_MODE=simulation` with virtual screen scenarios and virtual HID logging.
- Raspberry Pi mode placeholders for `/dev/video0`, `/dev/hidg0`, and `/dev/hidg1`.
- Optional AI monitor with mock and OpenAI-compatible providers.
- Approval workflow for approve, reject, dry-run, and execute.
- Mock, generic webhook, Discord webhook, WeChat webhook, generic SMS webhook, Telegram, and SMTP email notification providers with rate limiting.
- Responsive browser dashboard.

## Local Simulation Runbook

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`.

Log in with username `admin`. If `APP_PASSWORD_HASH` is empty, the local development password is `admin`.

Set `APP_MODE=simulation` in `.env`. Use the Simulator panel to switch scenarios:

- `normal_desktop`
- `waiting_for_confirmation`
- `error_dialog`
- `login_screen`
- `long_running_task_completed`
- `network_disconnected`

Click `Analyze Now` to run the mock AI analysis. Review the pending approval task, then approve, reject, dry-run, or execute it. In simulation mode, approved actions write to the virtual HID log instead of any device. Use `Send Test` in Notifications to test the active provider.

## Background AI Notifications

NeonBridge can monitor in the background and notify you when you are not connected to the dashboard. The background monitor still only creates approval tasks. It does not approve or execute KVM input by itself.

Example local configuration:

```env
AI_ENABLED=true
AI_PROVIDER=mock
AI_BACKGROUND_MONITOR_ENABLED=true
AI_MONITOR_INTERVAL_SECONDS=300
AI_NOTIFY_ONLY_WHEN_NO_CLIENTS=true

NOTIFICATIONS_ENABLED=true
NOTIFICATION_PROVIDER=mock
MAX_NOTIFICATIONS_PER_HOUR=10
```

Use one notification provider at a time:

```env
NOTIFICATION_PROVIDER=discord
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/change-me/change-me
```

```env
NOTIFICATION_PROVIDER=email
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USERNAME=alerts@example.com
SMTP_PASSWORD=change-me
SMTP_TO=you@example.com
```

```env
NOTIFICATION_PROVIDER=wechat
WECHAT_WEBHOOK_URL=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=change-me
```

```env
NOTIFICATION_PROVIDER=sms
SMS_WEBHOOK_URL=https://sms-gateway.example.com/send
SMS_TO=+15551234567
```

The SMS provider is intentionally generic. Point `SMS_WEBHOOK_URL` at your own SMS gateway or automation service. NeonBridge sends JSON with `to`, `message`, and `source`.

## Raspberry Pi Production Runbook

1. Prepare Raspberry Pi OS on a Pi model with USB OTG gadget support.
2. Clone or copy this repository to `/opt/neonbridge-kvm`.
3. Create a venv and install dependencies with `scripts/install_dependencies.sh`.
4. Connect laptop HDMI output to a USB HDMI capture card attached to the Pi.
5. Confirm video capture appears as `/dev/video0`:
   ```bash
   ls -l /dev/video0
   ```
6. Configure USB Gadget HID:
   ```bash
   sudo scripts/setup_usb_gadget.sh
   ```
7. Connect the Pi USB OTG port to the laptop USB port.
8. Confirm `/dev/hidg0` and `/dev/hidg1` exist:
   ```bash
   ls -l /dev/hidg0 /dev/hidg1
   ```
9. Copy `.env.example` to `.env` and set `APP_MODE=raspberry_pi`.
10. Configure auth by setting `APP_USERNAME` and `APP_PASSWORD_HASH`.
11. Configure AI provider if needed. Keep `AI_ENABLED=false` unless you are ready to use it.
12. Configure notification provider if needed.
13. Install the systemd service:
   ```bash
   sudo scripts/install_systemd_service.sh
   sudo systemctl start neonbridge-kvm
   sudo systemctl status neonbridge-kvm
   ```
14. Configure Nginx using `nginx/remote-pi-kvm.conf.example`.
15. Configure HTTPS, a private tunnel, or a VPN. Avoid exposing the service directly without TLS and network access controls.
16. Test `/video.mjpg` in the dashboard.
17. Test keyboard and mouse with a non-sensitive target screen.
18. Test AI monitor and verify it creates approval tasks rather than executing directly.
19. Test notification delivery.
20. Review audit logs from the dashboard.

## Configuration

Copy `.env.example` to `.env`. Important values:

- `APP_MODE=simulation | raspberry_pi`
- `APP_USERNAME`
- `APP_PASSWORD_HASH`
- `PUBLIC_BASE_URL`
- `AI_ENABLED`
- `AI_PROVIDER=mock | openai`
- `AI_API_KEY`
- `NOTIFICATIONS_ENABLED`
- `NOTIFICATION_PROVIDER=mock | webhook | discord | wechat | sms | telegram | email`

Generate a password hash from a Python shell:

```bash
python -c "from passlib.context import CryptContext; print(CryptContext(schemes=['bcrypt']).hash('change-me'))"
```

## Tests

```bash
pytest
```

## Notes

The Raspberry Pi HID implementation is intentionally minimal. For production keyboard layout fidelity, map browser key events to USB HID reports for the exact target keyboard layout. The local simulator is the primary complete path in this initial version.
