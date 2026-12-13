"""The YUDX 8-tool changer hardware.

This module writes the parts of a config that the changer owns and the printer
does not: the rear heater board set, the shared extruder, the per-tool heaters
and dock fans, the part and hotend fans on the carriage, and the Omron nozzle
probe.

The pin maps live in ``data/changer.json`` and come from ``CNCTrix/yudx-klipper``.
Nothing here is measured on a machine: dock positions, offsets and the macro
files are not part of this layer yet.
"""

from __future__ import annotations

from typing import Any, Mapping

HEATER_CHOICES = ("hydra", "micro4")
CARRIAGE_CHOICES = ("tool-lite", "direct")
MAX_TOOLS = 8
THEMISTOR_PLACEHOLDER = "REPLACE_WITH_YOUR_THERMISTOR"


def cartridge(name: str) -> str:
    """An ID as it reads in a sentence: ``tool-lite`` becomes ``Tool-lite``."""
    return name[:1].upper() + name[1:]


def board_for_tool(board: Mapping[str, Any], tool: int) -> str:
    """The MCU name that holds one tool's heater."""
    if board.get("mcu"):
        return str(board["mcu"])
    per_board = int(board.get("hotends_per_board") or 2)
    index = tool // per_board
    pair = f"{index * per_board + 1}_{index * per_board + per_board}"
    return f"{board.get('mcu_prefix', 'HOTEND')}_{pair}"


def pins_for_tool(board: Mapping[str, Any], tool: int) -> dict[str, str]:
    """Heater, thermistor and dock-fan pin for one tool, on its own board."""
    per_board = int(board.get("hotends_per_board") or 2)
    channel = tool % per_board
    pins = board.get("pins") or {}
    return {
        "heater": pins["heater"][channel],
        "thermistor": pins["thermistor"][channel],
        "dock_fan": pins["dock_fan"][channel],
    }


def _mcu_blocks(board: Mapping[str, Any], tools: int) -> list[str]:
    lines: list[str] = []
    boards = int(board.get("boards") or 1)
    if boards == 1:
        lines.extend([
            f"[mcu {board['mcu']}]",
            f"canbus_uuid: REPLACE_WITH_YOUR_{str(board['mcu']).upper()}_CAN_UUID",
            "",
        ])
        return lines
    per_board = int(board.get("hotends_per_board") or 2)
    used = (tools + per_board - 1) // per_board
    for index in range(used):
        name = board_for_tool(board, index * per_board)
        lines.extend([
            f"[mcu {name}]",
            f"canbus_uuid: REPLACE_WITH_YOUR_{name}_CAN_UUID",
            "",
        ])
    return lines


def _prefixed(mcu: str | None, pin: str) -> str:
    if not mcu or ":" in pin:
        return pin
    return f"{mcu}:{pin}"


def _motion_values(extruder: Mapping[str, Any]) -> list[str]:
    """The one shared stepper's numbers, from the YUDX toolhead."""
    return [
        f"microsteps: {extruder['microsteps']}",
        f"rotation_distance: {extruder['rotation_distance']}",
        f"gear_ratio: {extruder['gear_ratio']}",
    ]


def _common_values(
    hotend_cfg: Mapping[str, Any], filament: str
) -> list[str]:
    """What every tool states, stepper or not."""
    return [
        f"nozzle_diameter: {hotend_cfg.get('nozzle_diameter', '0.400')}",
        f"filament_diameter: {float(filament):.3f}",
        "max_extrude_cross_section: 5.0",
        "max_extrude_only_distance: 101.0",
    ]


def render_changer(
    *,
    selection: Any,
    changer: Mapping[str, Any],
    hotend_cfg: Mapping[str, Any],
    mainboard_pins: Mapping[str, Any],
    part_fan_pin: str | None,
    hotend_fan_pin: str | None,
) -> list[str]:
    """Every section the changer owns, as config lines."""
    board = changer["heater_board"]
    carriage = changer["carriage"]
    tools = int(changer["tools"])
    probe = changer["probe"]
    board_name = str(board["name"])
    carriage_name = str(carriage["name"])
    carriage_mcu = carriage.get("mcu")
    carriage_pins = carriage.get("pins") or {}

    out: list[str] = [
        "# " + "=" * 69,
        f"#  YUDX changer: {tools} tool{'s' if tools != 1 else ''}",
        f"#  Heater board: {board_name}",
        f"#  Carriage: {carriage_name}",
        "#  Dock positions, offsets and the macro files are not written here yet.",
        "# " + "=" * 69,
        "",
    ]
    out.extend(_mcu_blocks(board, tools))

    out.extend([
        "[save_variables]",
        "filename: ~/printer_data/config/variables.cfg",
        "# The changer macros keep current_tool_id and the dock row here.",
        "",
    ])

    if carriage_mcu:
        out.extend([
            f"[mcu {carriage_mcu}]",
            f"canbus_uuid: REPLACE_WITH_YOUR_{str(carriage_mcu).upper()}_CAN_UUID",
            "",
        ])
        uart = carriage_pins.get("E_UART_PIN")
        if uart:
            out.extend([
                "# The shared extruder driver is on the carriage board. Uncomment",
                "# these two lines after you check the current against your motor.",
                "# [tmc2209 extruder]",
                f"# uart_pin: {_prefixed(carriage_mcu, uart)}",
                "# run_current: 0.60",
                "",
            ])

    thermistor = hotend_cfg.get("thermistor", THEMISTOR_PLACEHOLDER)
    max_temp = hotend_cfg.get("max_temp", "270")
    motion = _motion_values(changer["extruder"])
    common = _common_values(hotend_cfg, selection.filament)

    for tool in range(tools):
        name = "extruder" if tool == 0 else f"extruder{tool}"
        pins = pins_for_tool(board, tool)
        heater_mcu = board_for_tool(board, tool)
        out.append(f"# T{tool}")
        out.append(f"[{name}]")
        if tool == 0:
            e_pins = carriage_pins
            if e_pins:
                out.extend([
                    f"step_pin: {_prefixed(carriage_mcu, e_pins['E_STEP_PIN'])}",
                    f"dir_pin: !{_prefixed(carriage_mcu, e_pins['E_DIR_PIN'])}",
                    f"enable_pin: !{_prefixed(carriage_mcu, e_pins['E_ENABLE_PIN'])}",
                ])
            else:
                out.extend([
                    f"step_pin: {mainboard_pins.get('step_pin', 'REPLACE_WITH_YOUR_E_STEP_PIN')}",
                    f"dir_pin: {mainboard_pins.get('dir_pin', 'REPLACE_WITH_YOUR_E_DIR_PIN')}",
                    f"enable_pin: {mainboard_pins.get('enable_pin', 'REPLACE_WITH_YOUR_E_ENABLE_PIN')}",
                ])
        else:
            out.append("# No step pins: this tool borrows the shared extruder stepper.")
        if tool == 0:
            out.extend(motion)
        out.extend(common)
        out.extend([
            f"heater_pin: {heater_mcu}:{pins['heater']}",
            f"sensor_type: {thermistor}",
            f"sensor_pin: {heater_mcu}:{pins['thermistor']}",
            "min_temp: 10",
            f"max_temp: {max_temp}",
            "control: pid",
            "pid_kp: 25.0",
            "pid_ki: 7.0",
            "pid_kd: 25.0",
            "# Run PID_CALIBRATE on every tool; these are starting values only.",
            "max_power: 1.0",
        ])
        if tool == 0:
            out.append("min_extrude_temp: 0")
            out.append(
                "# 0 on purpose: the dock latch moves the extruder while the "
                "nozzle is cold."
            )
        out.append("")
        out.extend([
            f"[heater_fan dock_fan_t{tool}]",
            f"pin: {heater_mcu}:{pins['dock_fan']}",
            f"heater: {name}",
            "heater_temp: 50.0",
            "max_power: 1.0",
            "shutdown_speed: 0.0",
            "kick_start_time: 0.10",
            "off_below: 0.1",
            "",
            f"[verify_heater {name}]",
            "check_gain_time: 20",
            "hysteresis: 10",
            "heating_gain: 1",
            "",
        ])

    controller_fan = board.get("controller_fan")
    if controller_fan:
        heaters = ", ".join(
            "extruder" if tool == 0 else f"extruder{tool}" for tool in range(tools)
        )
        out.extend([
            f"[{controller_fan['section']}]",
            f"pin: {board['mcu']}:{controller_fan['pin']}",
            f"heater: {heaters}",
            "max_power: 1.0",
            "shutdown_speed: 0.0",
            "kick_start_time: 0.10",
            "off_below: 0.1",
            "",
        ])

    probe_pin = carriage_pins.get("PROBE_PIN") if carriage_pins else selection.probe_pin
    if probe_pin:
        probe_pin = str(probe_pin).lstrip("^~!")
        probe_pin = f"^{_prefixed(carriage_mcu, probe_pin)}"
    else:
        probe_pin = "^REPLACE_WITH_YOUR_PROBE_PIN"
    out.extend([
        f"# {probe['name']} - the YUDX Z probe.",
        f"# {probe['wiring']}.",
        "[probe]",
        f"pin: {probe_pin}",
        "z_offset: 0.0",
    ])
    for key, value in probe["settings"].items():
        out.append(f"{key}: {value}")
    out.append("# Calibrate z_offset with PROBE_CALIBRATE.")
    out.append("")

    if carriage_pins:
        part_pin = _prefixed(carriage_mcu, carriage_pins["PART_FAN_PIN"])
        hotend_fan = _prefixed(carriage_mcu, carriage_pins["HOTEND_FAN_PIN"])
    else:
        part_pin = part_fan_pin or "REPLACE_WITH_YOUR_PART_FAN_PIN"
        hotend_fan = hotend_fan_pin or "REPLACE_WITH_YOUR_HOTEND_FAN_PIN"
    out.extend([
        "[fan]",
        f"pin: {part_pin}",
        "# One output: wire the two part-cooling blowers in parallel.",
        "kick_start_time: 0.5",
        "",
        "[fan_generic hotend_fan]",
        f"pin: {hotend_fan}",
        "max_power: 1.0",
        "shutdown_speed: 0.0",
        "kick_start_time: 0.10",
        "off_below: 0.1",
        "",
        "# The macros spin hotend_fan for the tool that is mounted; each parked "
        "tool cools on its own dock fan.",
        "# Dock LEDs are not written here yet.",
        "",
    ])
    return out
