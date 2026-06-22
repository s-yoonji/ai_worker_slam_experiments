#!/usr/bin/env bash

export ISAAC_ROS_WS=/workspaces/isaac_ros-dev
cd "${ISAAC_ROS_WS}" || return 1

source /opt/ros/jazzy/setup.bash

if [ -f install/setup.bash ]; then
  source install/setup.bash
fi

export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-0}"
export ROS_LOCALHOST_ONLY=0
unset RMW_IMPLEMENTATION

echo "ISAAC_ROS_WS=${ISAAC_ROS_WS}"
echo "ROS_DOMAIN_ID=${ROS_DOMAIN_ID}"
echo "ROS_LOCALHOST_ONLY=${ROS_LOCALHOST_ONLY}"
pwd
