from __future__ import annotations

import re
from typing import Any

import pandas as pd

AKLAN_MUNICIPALITIES = [
    "Altavas",
    "Balete",
    "Banga",
    "Batan",
    "Buruanga",
    "Ibajay",
    "Kalibo",
    "Lezo",
    "Libacao",
    "Madalag",
    "Makato",
    "Malay",
    "Malinao",
    "Nabas",
    "New Washington",
    "Numancia",
    "Tangalan",
]

SCHOOL_LEVEL_OPTIONS = [
    "Elementary",
    "Junior High School",
    "Senior High School",
    "Integrated School",
    "Other",
]

WIRED_ISP_OPTIONS = [
    "Fiber available",
    "DSL available",
    "No wired ISP available",
]

YES_NO_OPTIONS = ["Yes", "No"]

CONNECTION_STABILITY_OPTIONS = [
    "Stable",
    "Unstable",
    "Very slow",
    "Not applicable",
]

MOBILE_SIGNAL_OPTIONS = [
    "Strong",
    "Moderate",
    "Weak",
    "No signal",
]

MOBILE_DATA_RELIANCE_OPTIONS = [
    "Frequently",
    "Occasionally",
    "Rarely",
    "No",
]

LOCATION_OPTIONS = [
    "Urban",
    "Rural",
    "GIDA",
]

ACCESSIBILITY_OPTIONS = [
    "Concrete road",
    "Rough road",
    "Boat required",
    "Mountain trail",
]

ELECTRICITY_OPTIONS = [
    "24/7 stable",
    "Occasional outage",
    "Limited hours",
    "No electricity",
]

ACADEMIC_DISRUPTION_OPTIONS = [
    "Frequently",
    "Occasionally",
    "Rarely",
    "None",
]

QUESTIONNAIRE: list[dict[str, Any]] = [
    {
        "section": "School Profile",
        "field": "school_name",
        "label": "School Name",
        "type": "Short answer",
        "required": True,
        "choices": [],
        "used_in_scoring": False,
    },
    {
        "section": "School Profile",
        "field": "school_id",
        "label": "DepEd School ID",
        "type": "Short answer",
        "required": True,
        "choices": [],
        "used_in_scoring": False,
    },
    {
        "section": "School Profile",
        "field": "municipality",
        "label": "Municipality",
        "type": "Dropdown",
        "required": True,
        "choices": AKLAN_MUNICIPALITIES,
        "used_in_scoring": False,
    },
    {
        "section": "School Profile",
        "field": "barangay",
        "label": "Barangay",
        "type": "Short answer",
        "required": True,
        "choices": [],
        "used_in_scoring": False,
    },
    {
        "section": "School Profile",
        "field": "school_level",
        "label": "School Level",
        "type": "Multiple choice",
        "required": True,
        "choices": SCHOOL_LEVEL_OPTIONS,
        "used_in_scoring": False,
    },
    {
        "section": "Demand",
        "field": "total_enrollment",
        "label": "Total Enrollment",
        "type": "Number",
        "required": True,
        "choices": [],
        "used_in_scoring": True,
    },
    {
        "section": "Wired Internet Status",
        "field": "wired_isp_availability",
        "label": "Wired ISP availability",
        "type": "Multiple choice",
        "required": True,
        "choices": WIRED_ISP_OPTIONS,
        "used_in_scoring": True,
    },
    {
        "section": "Wired Internet Status",
        "field": "isp_subscribed",
        "label": "School currently subscribed to a wired ISP",
        "type": "Multiple choice",
        "required": True,
        "choices": YES_NO_OPTIONS,
        "used_in_scoring": True,
    },
    {
        "section": "Wired Internet Status",
        "field": "connection_stability",
        "label": "Current wired connection stability",
        "type": "Multiple choice",
        "required": True,
        "choices": CONNECTION_STABILITY_OPTIONS,
        "used_in_scoring": True,
    },
    {
        "section": "Wired Internet Status",
        "field": "average_speed_mbps",
        "label": "Average wired internet speed (Mbps)",
        "type": "Number",
        "required": True,
        "choices": [],
        "used_in_scoring": True,
    },
    {
        "section": "Mobile Data Connectivity",
        "field": "mobile_signal_strength",
        "label": "Mobile signal strength inside campus",
        "type": "Multiple choice",
        "required": True,
        "choices": MOBILE_SIGNAL_OPTIONS,
        "used_in_scoring": True,
    },
    {
        "section": "Mobile Data Connectivity",
        "field": "mobile_data_reliance",
        "label": "Teachers/students relying on personal mobile data for online tasks",
        "type": "Multiple choice",
        "required": True,
        "choices": MOBILE_DATA_RELIANCE_OPTIONS,
        "used_in_scoring": True,
    },
    {
        "section": "Location and Accessibility",
        "field": "location_classification",
        "label": "Location classification",
        "type": "Multiple choice",
        "required": True,
        "choices": LOCATION_OPTIONS,
        "used_in_scoring": True,
    },
    {
        "section": "Location and Accessibility",
        "field": "distance_from_municipal_proper_km",
        "label": "Distance from municipal proper (km)",
        "type": "Number",
        "required": True,
        "choices": [],
        "used_in_scoring": True,
    },
    {
        "section": "Location and Accessibility",
        "field": "site_accessibility",
        "label": "Site accessibility",
        "type": "Multiple choice",
        "required": True,
        "choices": ACCESSIBILITY_OPTIONS,
        "used_in_scoring": True,
    },
    {
        "section": "Infrastructure Readiness",
        "field": "electricity_status",
        "label": "Electricity status",
        "type": "Multiple choice",
        "required": True,
        "choices": ELECTRICITY_OPTIONS,
        "used_in_scoring": True,
    },
    {
        "section": "Infrastructure Readiness",
        "field": "secured_installation_area",
        "label": "Secured installation area available",
        "type": "Multiple choice",
        "required": True,
        "choices": YES_NO_OPTIONS,
        "used_in_scoring": True,
    },
    {
        "section": "Educational Need",
        "field": "academic_disruption",
        "label": "Academic disruption due to connectivity issues",
        "type": "Multiple choice",
        "required": True,
        "choices": ACADEMIC_DISRUPTION_OPTIONS,
        "used_in_scoring": True,
    },
]

STARLINK_SCORING_MATRIX = [
    {"Condition": "No wired ISP available", "Points": 40},
    {"Condition": "DSL available only", "Points": 10},
    {"Condition": "Mobile signal is moderate", "Points": 8},
    {"Condition": "Mobile signal is weak", "Points": 20},
    {"Condition": "No mobile signal", "Points": 30},
    {"Condition": "Personal mobile data used frequently", "Points": 10},
    {"Condition": "Personal mobile data used occasionally", "Points": 5},
    {"Condition": "Rural location", "Points": 10},
    {"Condition": "GIDA location", "Points": 25},
    {"Condition": "Distance from municipal proper is 5-14.9 km", "Points": 8},
    {"Condition": "Distance from municipal proper is 15-29.9 km", "Points": 15},
    {"Condition": "Distance from municipal proper is 30+ km", "Points": 20},
    {"Condition": "Accessibility requires rough road", "Points": 5},
    {"Condition": "Accessibility requires boat or mountain trail", "Points": 10},
    {"Condition": "Academic disruption is frequent", "Points": 15},
    {"Condition": "Academic disruption is occasional", "Points": 8},
    {"Condition": "Academic disruption is rare", "Points": 3},
    {"Condition": "Enrollment is 250-499", "Points": 10},
    {"Condition": "Enrollment is 500-749", "Points": 18},
    {"Condition": "Enrollment is 750-999", "Points": 24},
    {"Condition": "Enrollment is 1000-1499", "Points": 32},
    {"Condition": "Enrollment is 1500+", "Points": 40},
    {"Condition": "Electricity is limited", "Points": -15},
    {"Condition": "No electricity", "Points": -100},
    {"Condition": "No secured installation area", "Points": -15},
]

FIBER_SCORING_MATRIX = [
    {"Condition": "Fiber available but not subscribed", "Points": 35},
    {"Condition": "DSL available but not subscribed", "Points": 20},
    {"Condition": "Subscribed connection is unstable", "Points": 20},
    {"Condition": "Subscribed connection is very slow", "Points": 15},
    {"Condition": "Average speed is 0-4.9 Mbps", "Points": 20},
    {"Condition": "Average speed is 5-9.9 Mbps", "Points": 15},
    {"Condition": "Average speed is 10-24.9 Mbps", "Points": 8},
    {"Condition": "Personal mobile data used frequently", "Points": 5},
    {"Condition": "Personal mobile data used occasionally", "Points": 3},
    {"Condition": "Rural location", "Points": 3},
    {"Condition": "GIDA location", "Points": 5},
    {"Condition": "Academic disruption is frequent", "Points": 15},
    {"Condition": "Academic disruption is occasional", "Points": 8},
    {"Condition": "Academic disruption is rare", "Points": 3},
    {"Condition": "Enrollment is 250-499", "Points": 10},
    {"Condition": "Enrollment is 500-749", "Points": 18},
    {"Condition": "Enrollment is 750-999", "Points": 24},
    {"Condition": "Enrollment is 1000-1499", "Points": 32},
    {"Condition": "Enrollment is 1500+", "Points": 40},
    {"Condition": "Electricity is limited", "Points": -10},
    {"Condition": "No electricity", "Points": -100},
    {"Condition": "No secured installation area", "Points": -10},
]

FIELD_LABELS = {item["field"]: item["label"] for item in QUESTIONNAIRE}
FIELD_ORDER = [item["field"] for item in QUESTIONNAIRE]


def questionnaire_dataframe() -> pd.DataFrame:
    rows = []
    for item in QUESTIONNAIRE:
        rows.append(
            {
                "Section": item["section"],
                "Question": item["label"],
                "Field name": item["field"],
                "Type": item["type"],
                "Required": "Yes" if item["required"] else "No",
                "Used in scoring": "Yes" if item["used_in_scoring"] else "No",
                "Choices": ", ".join(item["choices"]) if item["choices"] else "",
            }
        )
    return pd.DataFrame(rows)


def scoring_matrix_dataframe(technology: str) -> pd.DataFrame:
    if technology.lower() == "starlink":
        return pd.DataFrame(STARLINK_SCORING_MATRIX)
    if technology.lower() == "fiber":
        return pd.DataFrame(FIBER_SCORING_MATRIX)
    raise ValueError("technology must be either 'starlink' or 'fiber'")


def blank_template_dataframe() -> pd.DataFrame:
    return pd.DataFrame(columns=FIELD_ORDER)


def _canonical_text(value: Any) -> str:
    if value is None or pd.isna(value):
        return ""
    return str(value).strip()


def _canonical_header(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


HEADER_ALIASES = {}
for item in QUESTIONNAIRE:
    HEADER_ALIASES[_canonical_header(item["field"])] = item["field"]
    HEADER_ALIASES[_canonical_header(item["label"])] = item["field"]

EXPLICIT_HEADER_ALIASES = {
    "district_municipality": "municipality",
    "school_type": "school_level",
    "total_enrollment_current_school_year": "total_enrollment",
    "is_fiber_isp_service_available_feasible_in_your_area": "wired_isp_availability",
    "if_available_is_the_school_subscribed_to_isp": "isp_subscribed",
    "wired_connection_quality_if_subscribed_connection_stability": "connection_stability",
    "is_there_mobile_signal_inside_school": "mobile_signal_strength",
    "are_teachers_students_relying_on_personal_mobile_data_for_online_tasks": "mobile_data_reliance",
    "estimate_distance_from_municipal_proper_poblacion_km": "distance_from_municipal_proper_km",
    "accessibility": "site_accessibility",
}
HEADER_ALIASES.update(EXPLICIT_HEADER_ALIASES)

DEFAULT_FIELD_VALUES = {
    "secured_installation_area": "Yes",
}


def standardize_dataframe_columns(df: pd.DataFrame) -> pd.DataFrame:
    renamed = {}
    for column in df.columns:
        canonical = _canonical_header(str(column))
        renamed[column] = HEADER_ALIASES.get(canonical, column)
    return df.rename(columns=renamed)


def missing_required_columns(df: pd.DataFrame) -> list[str]:
    available = set(df.columns)
    return [field for field in FIELD_ORDER if field not in available]


def _number_value(value: Any, default: float = 0.0) -> float:
    if value is None or _canonical_text(value) == "":
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _add_points(breakdown: list[dict[str, Any]], factor: str, points: int) -> int:
    breakdown.append({"Factor": factor, "Points": points})
    return points


def _enrollment_points(total_enrollment: float) -> int:
    if total_enrollment >= 1500:
        return 40
    if total_enrollment >= 1000:
        return 32
    if total_enrollment >= 750:
        return 24
    if total_enrollment >= 500:
        return 18
    if total_enrollment >= 250:
        return 10
    if total_enrollment > 0:
        return 4
    return 0


def _disruption_points(academic_disruption: str) -> int:
    return {
        "Frequently": 15,
        "Occasionally": 8,
        "Rarely": 3,
        "None": 0,
    }.get(academic_disruption, 0)


def _starlink_priority_band(score: int, eligible: bool) -> str:
    if not eligible:
        return "Not ready"
    if score >= 100:
        return "High"
    if score >= 70:
        return "Medium"
    if score >= 40:
        return "Low"
    return "Monitor"


def _fiber_priority_band(score: int, eligible: bool) -> str:
    if not eligible:
        return "Not ready"
    if score >= 85:
        return "High"
    if score >= 60:
        return "Medium"
    if score >= 35:
        return "Low"
    return "Monitor"


def _format_breakdown(items: list[dict[str, Any]]) -> str:
    return "; ".join(f"{item['Factor']} ({item['Points']:+d})" for item in items)


def _normalize_yes_no(value: Any) -> str:
    text = _canonical_text(value).lower()
    if text == "yes":
        return "Yes"
    if text == "no":
        return "No"
    return _canonical_text(value)


def _normalize_school_level(value: Any) -> str:
    text = _canonical_text(value).lower()
    if text == "high school":
        return "Junior High School"
    if text == "elementary":
        return "Elementary"
    if text == "integrated school":
        return "Integrated School"
    return _canonical_text(value)


def _normalize_wired_isp_availability(value: Any) -> str:
    text = _canonical_text(value).lower()
    if text == "":
        return "No wired ISP available"
    if "no wired isp" in text:
        return "No wired ISP available"
    if "starlink" in text or "satellite" in text or "satelite" in text or text == "smart":
        return "No wired ISP available"
    if "fiber" in text:
        return "Fiber available"
    if text == "yes - fiber/dsl available":
        return "Fiber available"
    if "dsl" in text or "cable" in text or "private owner" in text or "pisonet" in text:
        return "DSL available"
    return _canonical_text(value)


def _normalize_connection_stability(value: Any) -> str:
    text = _canonical_text(value).lower()
    if text == "stable":
        return "Stable"
    if text == "unstable":
        return "Unstable"
    if text == "very slow":
        return "Very slow"
    if text == "not applicable" or text == "":
        return "Not applicable"
    return _canonical_text(value)


def _normalize_mobile_signal_strength(value: Any) -> str:
    text = _canonical_text(value).lower()
    if text.startswith("strong"):
        return "Strong"
    if text.startswith("moderate"):
        return "Moderate"
    if text.startswith("weak"):
        return "Weak"
    if "no signal" in text:
        return "No signal"
    return _canonical_text(value)


def _normalize_mobile_data_reliance(value: Any) -> str:
    text = _canonical_text(value).lower()
    if text == "frequently":
        return "Frequently"
    if text == "occasionally":
        return "Occasionally"
    if text == "rarely":
        return "Rarely"
    if text == "no":
        return "No"
    return _canonical_text(value)


def _normalize_location_classification(value: Any) -> str:
    text = _canonical_text(value).lower()
    if text == "urban":
        return "Urban"
    if text == "rural":
        return "Rural"
    if text == "gida":
        return "GIDA"
    return _canonical_text(value)


def _normalize_site_accessibility(value: Any) -> str:
    text = _canonical_text(value).lower()
    if text == "":
        return "Concrete road"
    if "boat" in text:
        return "Boat required"
    if "mountain" in text or "walk" in text:
        return "Mountain trail"
    if "rough" in text or "habal" in text or "river" in text:
        return "Rough road"
    if "concrete" in text:
        return "Concrete road"
    return _canonical_text(value)


def _normalize_electricity_status(value: Any) -> str:
    text = _canonical_text(value).lower()
    if text.startswith("24/7"):
        return "24/7 stable"
    if "occasional" in text:
        return "Occasional outage"
    if "limited" in text:
        return "Limited hours"
    if "no electricity" in text:
        return "No electricity"
    return _canonical_text(value)


def _normalize_academic_disruption(value: Any) -> str:
    text = _canonical_text(value).lower()
    if text == "frequently":
        return "Frequently"
    if text == "occasionally":
        return "Occasionally"
    if text == "rarely":
        return "Rarely"
    if text == "none":
        return "None"
    return _canonical_text(value)


def normalize_record_values(record: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(record)
    normalized["school_level"] = _normalize_school_level(normalized.get("school_level"))
    normalized["wired_isp_availability"] = _normalize_wired_isp_availability(
        normalized.get("wired_isp_availability")
    )
    normalized["isp_subscribed"] = _normalize_yes_no(normalized.get("isp_subscribed"))
    normalized["connection_stability"] = _normalize_connection_stability(
        normalized.get("connection_stability")
    )
    normalized["mobile_signal_strength"] = _normalize_mobile_signal_strength(
        normalized.get("mobile_signal_strength")
    )
    normalized["mobile_data_reliance"] = _normalize_mobile_data_reliance(
        normalized.get("mobile_data_reliance")
    )
    normalized["location_classification"] = _normalize_location_classification(
        normalized.get("location_classification")
    )
    normalized["site_accessibility"] = _normalize_site_accessibility(
        normalized.get("site_accessibility")
    )
    normalized["electricity_status"] = _normalize_electricity_status(
        normalized.get("electricity_status")
    )
    normalized["academic_disruption"] = _normalize_academic_disruption(
        normalized.get("academic_disruption")
    )
    normalized["secured_installation_area"] = _normalize_yes_no(
        normalized.get("secured_installation_area") or DEFAULT_FIELD_VALUES["secured_installation_area"]
    )
    return normalized


def score_record(record: dict[str, Any]) -> dict[str, Any]:
    record = normalize_record_values(record)
    wired_isp_availability = _canonical_text(record.get("wired_isp_availability"))
    isp_subscribed = _canonical_text(record.get("isp_subscribed"))
    connection_stability = _canonical_text(record.get("connection_stability"))
    mobile_signal_strength = _canonical_text(record.get("mobile_signal_strength"))
    mobile_data_reliance = _canonical_text(record.get("mobile_data_reliance"))
    location_classification = _canonical_text(record.get("location_classification"))
    site_accessibility = _canonical_text(record.get("site_accessibility"))
    electricity_status = _canonical_text(record.get("electricity_status"))
    secured_installation_area = _canonical_text(record.get("secured_installation_area"))
    academic_disruption = _canonical_text(record.get("academic_disruption"))

    total_enrollment = _number_value(record.get("total_enrollment"))
    average_speed_mbps = _number_value(record.get("average_speed_mbps"))
    distance_from_municipal_proper_km = _number_value(
        record.get("distance_from_municipal_proper_km")
    )

    starlink_breakdown: list[dict[str, Any]] = []
    fiber_breakdown: list[dict[str, Any]] = []

    starlink_score = 0
    fiber_score = 0

    enrollment_points = _enrollment_points(total_enrollment)
    if enrollment_points:
        starlink_score += _add_points(
            starlink_breakdown,
            f"Enrollment of {int(total_enrollment)} learners",
            enrollment_points,
        )

    fiber_accessible = wired_isp_availability != "No wired ISP available"

    if fiber_accessible and enrollment_points:
        fiber_score += _add_points(
            fiber_breakdown,
            f"Enrollment of {int(total_enrollment)} learners",
            enrollment_points,
        )

    if wired_isp_availability == "No wired ISP available":
        starlink_score += _add_points(
            starlink_breakdown,
            "No wired ISP available in the area",
            40,
        )
    elif wired_isp_availability == "DSL available":
        starlink_score += _add_points(
            starlink_breakdown,
            "Only DSL is available in the area",
            10,
        )

    if wired_isp_availability == "Fiber available" and isp_subscribed == "No":
        fiber_score += _add_points(
            fiber_breakdown,
            "Fiber is available but the school is not subscribed",
            35,
        )
    elif wired_isp_availability == "DSL available" and isp_subscribed == "No":
        fiber_score += _add_points(
            fiber_breakdown,
            "DSL is available but the school is not subscribed",
            20,
        )

    if isp_subscribed == "Yes" and connection_stability == "Unstable":
        fiber_score += _add_points(
            fiber_breakdown,
            "Current wired connection is unstable",
            20,
        )
    elif isp_subscribed == "Yes" and connection_stability == "Very slow":
        fiber_score += _add_points(
            fiber_breakdown,
            "Current wired connection is very slow",
            15,
        )

    if isp_subscribed == "Yes":
        if 0 <= average_speed_mbps < 5:
            fiber_score += _add_points(
                fiber_breakdown,
                f"Average speed is {average_speed_mbps:.1f} Mbps",
                20,
            )
        elif average_speed_mbps < 10:
            fiber_score += _add_points(
                fiber_breakdown,
                f"Average speed is {average_speed_mbps:.1f} Mbps",
                15,
            )
        elif average_speed_mbps < 25:
            fiber_score += _add_points(
                fiber_breakdown,
                f"Average speed is {average_speed_mbps:.1f} Mbps",
                8,
            )

    mobile_signal_points = {
        "Strong": 0,
        "Moderate": 8,
        "Weak": 20,
        "No signal": 30,
    }.get(mobile_signal_strength, 0)
    if mobile_signal_points:
        starlink_score += _add_points(
            starlink_breakdown,
            f"Mobile signal is {mobile_signal_strength.lower()}",
            mobile_signal_points,
        )

    mobile_reliance_starlink_points = {
        "Frequently": 10,
        "Occasionally": 5,
        "Rarely": 0,
        "No": 0,
    }.get(mobile_data_reliance, 0)
    if mobile_reliance_starlink_points:
        starlink_score += _add_points(
            starlink_breakdown,
            f"Personal mobile data use is {mobile_data_reliance.lower()}",
            mobile_reliance_starlink_points,
        )

    if fiber_accessible:
        mobile_reliance_fiber_points = {
            "Frequently": 5,
            "Occasionally": 3,
            "Rarely": 0,
            "No": 0,
        }.get(mobile_data_reliance, 0)
        if mobile_reliance_fiber_points:
            fiber_score += _add_points(
                fiber_breakdown,
                f"Personal mobile data use is {mobile_data_reliance.lower()}",
                mobile_reliance_fiber_points,
            )

    location_starlink_points = {
        "Urban": 0,
        "Rural": 10,
        "GIDA": 25,
    }.get(location_classification, 0)
    if location_starlink_points:
        starlink_score += _add_points(
            starlink_breakdown,
            f"Location classification is {location_classification}",
            location_starlink_points,
        )

    if fiber_accessible:
        location_fiber_points = {
            "Urban": 0,
            "Rural": 3,
            "GIDA": 5,
        }.get(location_classification, 0)
        if location_fiber_points:
            fiber_score += _add_points(
                fiber_breakdown,
                f"Location classification is {location_classification}",
                location_fiber_points,
            )

    if distance_from_municipal_proper_km >= 30:
        starlink_score += _add_points(
            starlink_breakdown,
            f"Distance from municipal proper is {distance_from_municipal_proper_km:.1f} km",
            20,
        )
    elif distance_from_municipal_proper_km >= 15:
        starlink_score += _add_points(
            starlink_breakdown,
            f"Distance from municipal proper is {distance_from_municipal_proper_km:.1f} km",
            15,
        )
    elif distance_from_municipal_proper_km >= 5:
        starlink_score += _add_points(
            starlink_breakdown,
            f"Distance from municipal proper is {distance_from_municipal_proper_km:.1f} km",
            8,
        )

    if site_accessibility == "Rough road":
        starlink_score += _add_points(
            starlink_breakdown,
            "Site accessibility requires rough road access",
            5,
        )
    elif site_accessibility in {"Boat required", "Mountain trail"}:
        starlink_score += _add_points(
            starlink_breakdown,
            f"Site accessibility requires {site_accessibility.lower()}",
            10,
        )

    disruption_points = _disruption_points(academic_disruption)
    if disruption_points:
        starlink_score += _add_points(
            starlink_breakdown,
            f"Academic disruption is {academic_disruption.lower()}",
            disruption_points,
        )
        if fiber_accessible:
            fiber_score += _add_points(
                fiber_breakdown,
                f"Academic disruption is {academic_disruption.lower()}",
                disruption_points,
            )

    if electricity_status == "Occasional outage":
        starlink_score += _add_points(
            starlink_breakdown,
            "Electricity is affected by occasional outages",
            -5,
        )
        if fiber_accessible:
            fiber_score += _add_points(
                fiber_breakdown,
                "Electricity is affected by occasional outages",
                -5,
            )
    elif electricity_status == "Limited hours":
        starlink_score += _add_points(
            starlink_breakdown,
            "Electricity is available only for limited hours",
            -15,
        )
        if fiber_accessible:
            fiber_score += _add_points(
                fiber_breakdown,
                "Electricity is available only for limited hours",
                -10,
            )
    elif electricity_status == "No electricity":
        starlink_score += _add_points(
            starlink_breakdown,
            "No electricity on site",
            -100,
        )
        if fiber_accessible:
            fiber_score += _add_points(
                fiber_breakdown,
                "No electricity on site",
                -100,
            )

    if secured_installation_area == "No":
        starlink_score += _add_points(
            starlink_breakdown,
            "No secured installation area is available",
            -15,
        )
        if fiber_accessible:
            fiber_score += _add_points(
                fiber_breakdown,
                "No secured installation area is available",
                -10,
            )

    starlink_eligible = (
        electricity_status != "No electricity" and secured_installation_area == "Yes"
    )
    fiber_eligible = (
        fiber_accessible
        and electricity_status != "No electricity"
        and secured_installation_area == "Yes"
    )

    if not fiber_accessible:
        fiber_breakdown.append(
            {"Factor": "Fiber is not feasible because no wired ISP is available", "Points": 0}
        )

    if not starlink_eligible and not fiber_eligible:
        deployment_recommendation = "Infrastructure readiness first"
        recommendation_reason = (
            "The site is not deployment-ready because power or installation security needs to be "
            "addressed first."
        )
    elif wired_isp_availability == "No wired ISP available" and starlink_eligible:
        deployment_recommendation = "Starlink"
        recommendation_reason = (
            "Starlink is preferred because there is no wired ISP option available in the area."
        )
    elif wired_isp_availability == "Fiber available" and fiber_eligible:
        deployment_recommendation = "Fiber"
        recommendation_reason = (
            "Fiber is preferred because wired fiber service is already available in the area."
        )
    elif wired_isp_availability == "DSL available":
        if starlink_eligible and starlink_score >= fiber_score + 10:
            deployment_recommendation = "Starlink"
            recommendation_reason = (
                "Starlink is preferred because DSL availability is weak compared with the site's "
                "remoteness and mobile limitations."
            )
        elif fiber_eligible:
            deployment_recommendation = "Fiber"
            recommendation_reason = (
                "Fiber is preferred because a wired ISP path exists and scores competitively."
            )
        else:
            deployment_recommendation = "Starlink"
            recommendation_reason = (
                "Starlink is the remaining deployable option under current site conditions."
            )
    elif fiber_eligible:
        deployment_recommendation = "Fiber"
        recommendation_reason = "Fiber is the more feasible deployment path for this site."
    else:
        deployment_recommendation = "Starlink"
        recommendation_reason = "Starlink is the more feasible deployment path for this site."

    recommended_score = 0
    if deployment_recommendation == "Starlink":
        recommended_score = starlink_score
    elif deployment_recommendation == "Fiber":
        recommended_score = fiber_score

    return {
        "starlink_score": int(starlink_score),
        "fiber_score": int(fiber_score),
        "starlink_eligible": starlink_eligible,
        "fiber_eligible": fiber_eligible,
        "starlink_priority_band": _starlink_priority_band(int(starlink_score), starlink_eligible),
        "fiber_priority_band": _fiber_priority_band(int(fiber_score), fiber_eligible),
        "deployment_recommendation": deployment_recommendation,
        "recommendation_reason": recommendation_reason,
        "recommended_score": int(recommended_score),
        "starlink_breakdown": starlink_breakdown,
        "fiber_breakdown": fiber_breakdown,
        "starlink_score_details": _format_breakdown(starlink_breakdown),
        "fiber_score_details": _format_breakdown(fiber_breakdown),
    }


def build_export_row(record: dict[str, Any]) -> dict[str, Any]:
    normalized = {}
    for field in FIELD_ORDER:
        value = record.get(field, DEFAULT_FIELD_VALUES.get(field, ""))
        normalized[field] = "" if value is None else value

    normalized = normalize_record_values(normalized)

    if normalized.get("wired_isp_availability") == "No wired ISP available":
        normalized["isp_subscribed"] = "No"
        normalized["connection_stability"] = "Not applicable"
        normalized["average_speed_mbps"] = 0
    elif normalized.get("isp_subscribed") != "Yes":
        normalized["connection_stability"] = "Not applicable"
        normalized["average_speed_mbps"] = 0

    scored = score_record(normalized)
    normalized.update(
        {
            "starlink_score": scored["starlink_score"],
            "fiber_score": scored["fiber_score"],
            "starlink_eligible": scored["starlink_eligible"],
            "fiber_eligible": scored["fiber_eligible"],
            "starlink_priority_band": scored["starlink_priority_band"],
            "fiber_priority_band": scored["fiber_priority_band"],
            "deployment_recommendation": scored["deployment_recommendation"],
            "recommendation_reason": scored["recommendation_reason"],
            "recommended_score": scored["recommended_score"],
            "starlink_score_details": scored["starlink_score_details"],
            "fiber_score_details": scored["fiber_score_details"],
        }
    )
    return normalized


def score_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    standardized = standardize_dataframe_columns(df.copy())
    for field, default in DEFAULT_FIELD_VALUES.items():
        if field not in standardized.columns:
            standardized[field] = default
    missing = missing_required_columns(standardized)
    if missing:
        missing_labels = ", ".join(FIELD_LABELS[field] for field in missing)
        raise ValueError(f"Missing required columns: {missing_labels}")

    rows = []
    for _, row in standardized.iterrows():
        record = {field: row.get(field, "") for field in FIELD_ORDER}
        rows.append(build_export_row(record))

    scored_df = pd.DataFrame(rows)
    extra_columns = [
        column
        for column in standardized.columns
        if column not in scored_df.columns and column not in FIELD_ORDER
    ]
    for column in extra_columns:
        scored_df[column] = standardized[column].values

    output_columns = FIELD_ORDER + [
        "starlink_score",
        "fiber_score",
        "starlink_eligible",
        "fiber_eligible",
        "starlink_priority_band",
        "fiber_priority_band",
        "deployment_recommendation",
        "recommendation_reason",
        "recommended_score",
        "starlink_score_details",
        "fiber_score_details",
    ]
    remaining_columns = [column for column in scored_df.columns if column not in output_columns]
    return scored_df[output_columns + remaining_columns]





