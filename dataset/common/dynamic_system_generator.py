from __future__ import annotations

import random

from datetime import datetime, timedelta
from typing import Any


# ==========================================================
# Supported Styles
# ==========================================================

SYSTEM_STYLES = [
    "android",
    "ios",
    "macos",
    "windows",
    "ubuntu",
]

ICON_DENSITIES = [
    "minimal",
    "balanced",
    "full",
]

STATUS_BAR_VARIANTS = [
    "default",
    "compact",
]

CELLULAR_TYPES = [
    "5G",
    "LTE",
    "4G",
]

STYLE_ALIASES = {
    "andriod": "android",
    "iphone": "ios",
    "ipad": "ios",
    "mac": "macos",
    "mac_os": "macos",
    "window": "windows",
    "win": "windows",
    "ubutu": "ubuntu",
    "ubutus": "ubuntu",
    "linux": "ubuntu",
}


# ==========================================================
# Material Icon Names
#
# The template can draw platform-specific SVG/CSS icons
# using each item's semantic "id".
# ==========================================================

NOTIFICATION_ICONS = [
    "notifications",
    "chat",
    "mail",
    "event",
    "download",
    "call",
    "photo_camera",
    "music_note",
    "cloud_done",
    "task_alt",
]

SYSTEM_STATE_ICONS = [
    "alarm",
    "bluetooth",
    "do_not_disturb_on",
    "location_on",
    "screen_rotation",
    "vpn_key",
    "headphones",
    "cast",
]

STYLE_STATE_ICONS = {
    "android": SYSTEM_STATE_ICONS,
    "ios": [
        "alarm",
        "bluetooth",
        "do_not_disturb_on",
        "location_on",
        "vpn_key",
        "headphones",
    ],
    "macos": [
        "bluetooth",
        "do_not_disturb_on",
        "location_on",
        "vpn_key",
        "headphones",
    ],
    "windows": [
        "bluetooth",
        "do_not_disturb_on",
        "location_on",
        "vpn_key",
        "headphones",
    ],
    "ubuntu": [
        "bluetooth",
        "do_not_disturb_on",
        "location_on",
        "vpn_key",
    ],
}


# ==========================================================
# Helpers
# ==========================================================

def generate_time_text(
    use_24_hour: bool = True,
) -> str:
    value = datetime.now() + timedelta(
        minutes=random.randint(-600, 600)
    )

    if use_24_hour:
        return value.strftime("%H:%M")

    return value.strftime("%I:%M").lstrip("0")


def normalize_style(
    style: str,
) -> str:
    value = str(style).strip().lower()
    value = STYLE_ALIASES.get(value, value)

    if value not in SYSTEM_STYLES:
        raise ValueError(
            f"Unsupported system style: {style!r}. "
            f"Choose from {SYSTEM_STYLES}."
        )

    return value


def resolve_system_style(
    style: str | None,
    viewport: dict[str, Any] | None,
) -> str:
    if style is not None and style.strip().lower() != "random":
        return normalize_style(style)

    if viewport:
        name = str(viewport.get("name", "")).lower()
        category = str(viewport.get("category", "")).lower()
        width = int(viewport.get("width", 390))

        if "iphone" in name or "ipad" in name:
            return "ios"

        if "android" in name:
            return "android"

        if "mac" in name:
            return "macos"

        if "windows" in name:
            return "windows"

        if "ubuntu" in name:
            return "ubuntu"

        if category in {"mobile", "tablet"}:
            return random.choice(["android", "ios"])

        if category in {"desktop", "laptop"} or width >= 1024:
            return random.choice([
                "macos",
                "windows",
                "ubuntu",
            ])

        return random.choice(["android", "ios"])

    # Preserve the original mobile-oriented default.
    return "android"


def sample_icons(
    choices: list[str],
    density: str,
    minimal_max: int,
    balanced_max: int,
    full_max: int,
) -> list[str]:
    limits = {
        "minimal": (0, minimal_max),
        "balanced": (6, balanced_max),
        "full": (full_max, full_max),
    }

    lower, upper = limits[density]
    upper = min(upper, len(choices))
    lower = min(lower, upper)

    count = random.randint(lower, upper)

    return random.sample(
        choices,
        k=count,
    )


def make_icon(
    semantic_id: str,
    icon_name: str,
    label: str,
    *,
    text: str | None = None,
    level: int | None = None,
    active: bool = True,
) -> dict[str, Any]:
    return {
        "id": semantic_id,
        "icon": icon_name,
        "label": label,
        "text": text,
        "level": level,
        "active": active,

        # Canonical small-element annotation class.
        "annotation_class": "icon",
    }


# ==========================================================
# System Generator
# ==========================================================

def generate_system_data(
    style: str | None = None,
    icon_density: str = "random",
    viewport: dict[str, Any] | None = None,
    top_bar: bool | None = None,
) -> dict[str, Any]:
    """
    Generate platform-specific system chrome.

    Examples:
        generate_system_data()

        generate_system_data(
            style="android",
            icon_density="full",
        )

        generate_system_data(
            style="ios",
            icon_density="full",
        )

        generate_system_data(
            style="macos",
            icon_density="full",
        )

        generate_system_data(
            style="windows",
            icon_density="full",
            top_bar=True,
        )

        generate_system_data(
            style="random",
            viewport=viewport,
        )

    Windows normally uses a bottom taskbar.
    Set top_bar=True for a synthetic top placement.
    """

    platform = resolve_system_style(
        style,
        viewport,
    )

    density = str(icon_density).strip().lower()

    if density == "random":
        density = random.choice(ICON_DENSITIES)

    if density not in ICON_DENSITIES:
        raise ValueError(
            f"Unsupported icon density: {icon_density!r}. "
            f"Choose from {ICON_DENSITIES} or 'random'."
        )

    is_mobile = platform in {"android", "ios"}
    is_desktop = not is_mobile

    # ------------------------------------------------------
    # Time and Date
    # ------------------------------------------------------

    value = datetime.now() + timedelta(
        minutes=random.randint(-600, 600)
    )

    use_24_hour = random.random() < 0.75

    time_text = (
        value.strftime("%H:%M")
        if use_24_hour
        else value.strftime("%I:%M").lstrip("0")
    )

    time_period = (
        None
        if use_24_hour
        else value.strftime("%p")
    )

    date_text = value.strftime("%Y-%m-%d")
    short_date_text = value.strftime("%m/%d/%Y")
    weekday_text = value.strftime("%a")
    desktop_time_text = value.strftime("%a %b %d %H:%M")

    # ------------------------------------------------------
    # Notifications and System States
    # ------------------------------------------------------

    # iOS status bars do not display Android-style
    # application notification icons.
    notification_icons = (
        sample_icons(
            NOTIFICATION_ICONS,
            density,
            minimal_max=1,
            balanced_max=4,
            full_max=9,
        )
        if platform == "android"
        else []
    )

    state_choices = STYLE_STATE_ICONS[platform]

    system_states = sample_icons(
        state_choices,
        density,
        minimal_max=3,
        balanced_max=5,
        full_max=(
            6
            if platform == "ios"
            else 7
        ),
    )

    # ------------------------------------------------------
    # Connectivity
    # ------------------------------------------------------

    airplane_mode = (
        False
        if density == "full"
        else is_mobile and random.random() < 0.08
    )

    cellular_available = (
        is_mobile
        and not airplane_mode
        and (
            density == "full"
            or random.random() < 0.95
        )
    )

    wifi_connected = (
        density == "full"
        or random.random() < 0.85
    )

    cellular_level = (
        random.randint(1, 4)
        if cellular_available
        else 0
    )

    wifi_level = (
        random.randint(1, 3)
        if wifi_connected
        else 0
    )

    # ------------------------------------------------------
    # Battery
    # ------------------------------------------------------

    battery_level = random.randint(8, 100)
    charging = random.random() < 0.18

    battery_saver = (
        not charging
        and battery_level <= 25
        and random.random() < 0.45
    )

    battery_visible = (
        is_mobile
        or density == "full"
        or random.random() < 0.80
    )

    show_battery_percentage = (
        density == "full"
        or random.random() < 0.60
    )

    # ------------------------------------------------------
    # Platform Layout
    # ------------------------------------------------------

    layouts = {
        "android": {
            "kind": "status_bar",
            "position": "top",
            "height": 28,
            "icon_style": "android",
            "clock_position": "left",
            "center_content": None,
        },
        "ios": {
            "kind": "status_bar",
            "position": "top",
            "height": 44,
            "icon_style": "ios",
            "clock_position": "left",
            "center_content": None,
        },
        "macos": {
            "kind": "menu_bar",
            "position": "top",
            "height": 28,
            "icon_style": "macos",
            "clock_position": "right",
            "center_content": None,
        },
        "windows": {
            "kind": "taskbar",
            "position": "bottom",
            "height": 48,
            "icon_style": "windows",
            "clock_position": "right",
            "center_content": None,
        },
        "ubuntu": {
            "kind": "top_panel",
            "position": "top",
            "height": 30,
            "icon_style": "ubuntu",
            "clock_position": "center",
            "center_content": "clock",
        },
    }

    layout = dict(layouts[platform])

    if top_bar is not None:
        layout["position"] = (
            "top"
            if top_bar
            else "bottom"
        )

    ios_device_variant = (
        random.choice([
            "classic",
            "notch",
            "dynamic_island",
        ])
        if platform == "ios"
        else None
    )

    if platform == "ios":
        layout["height"] = (
            28
            if ios_device_variant == "classic"
            else 44
            if ios_device_variant == "notch"
            else 54
        )

    # ------------------------------------------------------
    # Left Icons
    # ------------------------------------------------------

    left_icons = [
        make_icon(
            semantic_id=f"notification_{index}",
            icon_name=icon_name,
            label=icon_name.replace("_", " ").title(),
        )
        for index, icon_name in enumerate(
            notification_icons
        )
    ]

    if platform == "macos":
        left_icons = [
            make_icon(
                "system_menu",
                "laptop_mac",
                "System menu",
            ),
        ]

    elif platform == "windows":
        left_icons = [
            make_icon(
                "start",
                "window",
                "Start",
            ),
            make_icon(
                "search",
                "search",
                "Search",
            ),
        ]

        if density != "minimal":
            left_icons.extend([
                make_icon(
                    "task_view",
                    "view_quilt",
                    "Task view",
                ),
                make_icon(
                    "file_manager",
                    "folder",
                    "File Explorer",
                ),
            ])

        if density == "full":
            left_icons.extend([
                make_icon(
                    "browser",
                    "public",
                    "Browser",
                ),
                make_icon(
                    "terminal",
                    "terminal",
                    "Terminal",
                ),
                make_icon(
                    "settings",
                    "settings",
                    "Settings",
                ),
            ])

    elif platform == "ubuntu":
        left_icons = [
            make_icon(
                "activities",
                "apps",
                "Activities",
            ),
        ]

    # ------------------------------------------------------
    # Right Icons
    # ------------------------------------------------------

    right_icons = [
        make_icon(
            semantic_id=icon_name,
            icon_name=icon_name,
            label=icon_name.replace("_", " ").title(),
        )
        for icon_name in system_states
    ]

    if airplane_mode:
        right_icons.append(
            make_icon(
                "airplane_mode",
                "airplanemode_active",
                "Airplane mode",
            )
        )

    if cellular_available:
        right_icons.append(
            make_icon(
                "cellular",
                "signal_cellular_alt",
                "Cellular signal",
                text=random.choice(CELLULAR_TYPES),
                level=cellular_level,
            )
        )

    if wifi_connected:
        right_icons.append(
            make_icon(
                "wifi",
                "wifi",
                "Wi-Fi",
                level=wifi_level,
            )
        )

    if is_desktop:
        right_icons.append(
            make_icon(
                "volume",
                "volume_up",
                "Volume",
            )
        )

        if density == "full":
            right_icons.append(
                make_icon(
                    "keyboard_layout",
                    "keyboard",
                    "Keyboard layout",
                    text=random.choice([
                        "EN",
                        "US",
                        "KR",
                    ]),
                )
            )

    if battery_visible:
        right_icons.append(
            make_icon(
                "battery",
                (
                    "battery_charging_full"
                    if charging
                    else "battery_saver"
                    if battery_saver
                    else "battery_full"
                ),
                "Battery",
                text=(
                    f"{battery_level}%"
                    if show_battery_percentage
                    else None
                ),
                level=battery_level,
            )
        )

    if platform == "macos":
        right_icons.append(
            make_icon(
                "control_center",
                "tune",
                "Control Center",
            )
        )

    elif platform == "windows":
        right_icons.append(
            make_icon(
                "notification_center",
                "notifications",
                "Notification center",
            )
        )

    elif platform == "ubuntu":
        right_icons.append(
            make_icon(
                "system_menu",
                "expand_more",
                "System menu",
            )
        )

    cellular_icon = next(
        (
            item
            for item in right_icons
            if item["id"] == "cellular"
        ),
        None,
    )

    # ------------------------------------------------------
    # Output
    # ------------------------------------------------------

    return {
        # Existing fields
        "status_bar_variant": random.choice(
            STATUS_BAR_VARIANTS
        ),
        "time_text": time_text,
        "notifications": {
            "icons": notification_icons,
            "count": len(notification_icons),
        },
        "system_states": system_states,
        "cellular": {
            "available": cellular_available,
            "level": cellular_level,
            "type": (
                cellular_icon["text"]
                if cellular_icon
                else None
            ),
        },
        "wifi": {
            "connected": wifi_connected,
            "level": wifi_level,
        },
        "battery": {
            "level": battery_level,
            "charging": charging,
            "battery_saver": battery_saver,
            "visible": battery_visible,
            "show_percentage": show_battery_percentage,
        },

        # New platform/style fields
        "style": platform,
        "platform": platform,
        "icon_density": density,
        "is_mobile": is_mobile,
        "is_desktop": is_desktop,
        "airplane_mode": airplane_mode,
        "layout": layout,
        "ios_device_variant": ios_device_variant,

        # Time/date fields
        "use_24_hour": use_24_hour,
        "time_period": time_period,
        "date_text": date_text,
        "short_date_text": short_date_text,
        "weekday_text": weekday_text,
        "desktop_time_text": desktop_time_text,

        # Ordered icon groups for the template
        "left_icons": left_icons,
        "right_icons": right_icons,

        # Desktop menu fields
        "desktop": {
            "app_name": random.choice([
                "Files",
                "Browser",
                "Settings",
                "Calendar",
                "Notes",
                "Terminal",
            ]),
            "menu_items": (
                [
                    "File",
                    "Edit",
                    "View",
                    "Window",
                    "Help",
                ]
                if platform == "macos"
                else []
            ),
            "activities_text": "Activities",
            "show_tray_expander": (
                platform == "windows"
                and density != "minimal"
            ),
        },

        # Responsive hints; template applies these.
        "display": {
            "icon_size": (
                16
                if platform == "macos"
                else 18
                if is_mobile
                else 20
            ),
            "icon_gap": (
                4
                if density == "full"
                else 7
            ),
            "overflow_strategy": "hide_low_priority",
        },
    }