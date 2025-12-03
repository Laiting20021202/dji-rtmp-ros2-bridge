#!/usr/bin/env bash
set -euo pipefail

# One-command helper: start MediaMTX via Docker and run the ROS 2 RTMP bridge node.

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PKG_DIR="${ROOT_DIR}/rtmp_image_bridge"
CONFIG_PATH="${PKG_DIR}/config/mediamtx.yml"
CONTAINER_NAME="rtmp_bridge_mediamtx"

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker is required but not found." >&2
  exit 1
fi

if ! command -v ros2 >/dev/null 2>&1; then
  echo "ros2 CLI not found. Source your workspace (e.g., source install/setup.bash)." >&2
  exit 1
fi

# Host IP used in the RTMP URL; override with HOST_IP env if needed.
HOST_IP="${HOST_IP:-$(hostname -I | awk '{print $1}')}"
BASE_URL="rtmp://${HOST_IP}:1935/live"
# Optional stream key override; keep empty for shortest URL.
STREAM_KEY="${STREAM_KEY:-}"

if docker ps -q -f "name=^${CONTAINER_NAME}$" >/dev/null 2>&1 && [ -n "$(docker ps -q -f "name=^${CONTAINER_NAME}$")" ]; then
  echo "Reusing existing MediaMTX container: ${CONTAINER_NAME}"
  MTX_PID=""
else
  echo "Starting MediaMTX (Docker container: ${CONTAINER_NAME})..."
  docker run --rm --name "${CONTAINER_NAME}" \
    -p 1935:1935 -p 8554:8554 \
    -v "${CONFIG_PATH}:/mediamtx.yml" \
    bluenviron/mediamtx:latest >/tmp/mediamtx.log 2>&1 &
  MTX_PID=$!
  trap 'if [ -n "${MTX_PID:-}" ]; then docker stop "${CONTAINER_NAME}" >/dev/null 2>&1 || true; fi' EXIT
fi

echo "RTMP base URL: ${BASE_URL}"
echo "Launching ROS 2 node..."
if [ -n "${STREAM_KEY}" ]; then
  echo "Using custom stream key: ${STREAM_KEY}"
  ros2 run rtmp_image_bridge rtmp_receiver --ros-args -p rtmp_base_url:="${BASE_URL}" -p stream_key:="${STREAM_KEY}"
else
  echo "No stream key (short URL)."
  ros2 run rtmp_image_bridge rtmp_receiver --ros-args -p rtmp_base_url:="${BASE_URL}"
fi
