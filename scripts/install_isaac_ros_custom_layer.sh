#!/usr/bin/env bash
set -euo pipefail

KEY="ai_worker_vslam_nvblox"
SRC_DOCKERFILE="docker/Dockerfile.${KEY}"
DST_DIR="/etc/isaac-ros-cli/docker"
DST_DOCKERFILE="${DST_DIR}/Dockerfile.${KEY}"

if [ ! -f "${SRC_DOCKERFILE}" ]; then
  echo "Missing ${SRC_DOCKERFILE}"
  exit 1
fi

if [ ! -d "${DST_DIR}" ]; then
  echo "${DST_DIR} does not exist."
  echo "Run this on the host first:"
  echo "  sudo isaac-ros init docker"
  exit 1
fi

echo "Installing ${SRC_DOCKERFILE} -> ${DST_DOCKERFILE}"
sudo cp "${SRC_DOCKERFILE}" "${DST_DOCKERFILE}"

echo "Installed:"
ls -l "${DST_DOCKERFILE}"

echo
echo "Make sure \${ISAAC_ROS_WS}/.isaac-ros-cli/config.yaml contains:"
echo "docker:"
echo "  image:"
echo "    additional_image_keys:"
echo "      - ${KEY}"
