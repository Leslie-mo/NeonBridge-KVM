#!/usr/bin/env bash
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Run as root on the Raspberry Pi."
  exit 1
fi

install -m 0644 systemd/neonbridge-kvm.service /etc/systemd/system/neonbridge-kvm.service
systemctl daemon-reload
systemctl enable neonbridge-kvm.service
echo "Installed neonbridge-kvm.service. Start it with: sudo systemctl start neonbridge-kvm"
