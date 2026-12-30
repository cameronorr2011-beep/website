"""Shared geometry constants for the agent-machine set (metres)."""

# Core gyroscope
CORE = (0.0, 3.50, 2.15)
CORE_PED_R = 0.40
PORT = (0.50, 2.78, 1.78)          # tool input port on the pedestal (front-right)
PORT_N = (0.42, -0.88, 0.20)

# Workbench and tools
BENCH_C = (-1.25, 1.45)
BENCH_TOP_Z = 0.96
TOOL_TOP_Z = 1.02
TOOL_X = {"API": -2.15, "READ": -1.70, "CODE": -1.25, "SEARCH": -0.80}
TOOL_Y = 1.45

# Robot arm
ARM_BASE = (0.10, 1.75, 0.0)
SH_Z = 1.04                 # shoulder height above floor
L1 = 0.72                   # shoulder -> elbow
L2 = 0.62                   # elbow -> wrist
GRIP = 0.21                 # wrist -> tool socket
L2E = L2 + GRIP
HOME = (0.72, 1.78, 1.86)

# Memory shelf (left wall)
SH_X = -2.80
SHELF_Z = [1.55, 2.07, 2.59, 3.11, 3.63]
SLOT_Y = [2.85 + 0.30 * i for i in range(8)]
CUBE = 0.155

# Context tank
TANK = (2.45, 3.05)
TANK_R = 0.52
LIQ_R = 0.485
LIQ_Z0 = 0.26
LIQ_H = 1.86
RIM_Z = 2.12
OVERFLOW_ANG = 205.0         # degrees, direction of the spill lip from tank centre

# Loop track
TRACK_C = (0.0, 3.55)
TRACK_RX = 1.85
TRACK_RY = 1.20
TRACK_Z = 1.08
STATION_ANG = {"PLAN": 90.0, "ACT": 180.0, "OBSERVE": 270.0, "REPEAT": 0.0}
