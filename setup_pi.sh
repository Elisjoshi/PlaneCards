#!/usr/bin/env bash
# PlaneCards — Raspberry Pi setup script
# Run once on a fresh Pi OS Lite (64-bit) install.
# Usage: bash setup_pi.sh
# Note: make executable with: chmod +x setup_pi.sh
set -euo pipefail

echo "=== PlaneCards Pi Setup ==="

# ── System packages ───────────────────────────────────────────────────────────
echo "[1/6] Installing system packages..."
sudo apt-get update -qq
sudo apt-get install -y \
    git python3-pip python3-venv \
    libopenjp2-7 libtiff5 libatlas-base-dev \
    dump1090-mutability \
    gpsd gpsd-clients

# ── Enable SPI (required for e-paper) ────────────────────────────────────────
echo "[2/6] Enabling SPI interface..."
if ! grep -q "^dtparam=spi=on" /boot/config.txt; then
    echo "dtparam=spi=on" | sudo tee -a /boot/config.txt
    echo "  SPI enabled — reboot required after setup."
fi

# ── Waveshare e-Paper library ─────────────────────────────────────────────────
echo "[3/6] Installing Waveshare e-Paper library..."
if [ ! -d "$HOME/e-Paper" ]; then
    git clone --depth 1 https://github.com/waveshare/e-Paper "$HOME/e-Paper"
fi
pip3 install --break-system-packages \
    "$HOME/e-Paper/RaspberryPi_JetsonNano/python/"

# ── Python dependencies ───────────────────────────────────────────────────────
echo "[4/6] Installing Python dependencies..."
pip3 install --break-system-packages \
    pillow gpiozero numpy RPi.GPIO

# ── Set platform to pi ────────────────────────────────────────────────────────
echo "[5/6] Setting PLATFORM = pi in config..."
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CONFIG="$SCRIPT_DIR/aircraft_cards/app/config.py"
sed -i 's/^PLATFORM = "mac"/PLATFORM = "pi"/' "$CONFIG"
echo "  Config updated."

# ── systemd service ───────────────────────────────────────────────────────────
echo "[6/6] Installing systemd service..."
SERVICE_SRC="$SCRIPT_DIR/planecards.service"
sudo cp "$SERVICE_SRC" /etc/systemd/system/planecards.service
sudo systemctl daemon-reload
sudo systemctl enable planecards.service
echo "  Service enabled. Start with: sudo systemctl start planecards"

echo ""
echo "=== Setup complete ==="
echo "Next steps:"
echo "  1. Reboot to activate SPI: sudo reboot"
echo "  2. After reboot, start the app: sudo systemctl start planecards"
echo "  3. Check logs: journalctl -u planecards -f"
