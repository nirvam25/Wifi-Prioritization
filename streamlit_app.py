from __future__ import annotations

import pandas as pd
import streamlit as st

from survey_logic import (
    ACCESSIBILITY_OPTIONS,
    ACADEMIC_DISRUPTION_OPTIONS,
    AKLAN_MUNICIPALITIES,
    CONNECTION_STABILITY_OPTIONS,
    ELECTRICITY_OPTIONS,
    FIELD_ORDER,
    LOCATION_OPTIONS,
    MOBILE_DATA_RELIANCE_OPTIONS,
    MOBILE_SIGNAL_OPTIONS,
    SCHOOL_LEVEL_OPTIONS,
    WIRED_ISP_OPTIONS,
    YES_NO_OPTIONS,
    blank_template_dataframe,
    build_export_row,
    questionnaire_dataframe,
    score_dataframe,
    score_record,
    scoring_matrix_dataframe,
)

st.set_page_config(page_title="DICT Wi-Fi Prioritization", layout="wide")

if "session_responses" not in st.session_state:
    st.session_state.session_responses = pd.DataFrame()


def _numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    return pd.to_numeric(df[column], errors="coerce").fillna(0)


def _starlink_basis(row: pd.Series) -> str:
    reasons: list[str] = []

    wired_isp = str(row.get("wired_isp_availability", "")).strip()
    if wired_isp == "No wired ISP available":
        reasons.append("No wired ISP")
    elif wired_isp == "DSL available":
        reasons.append("DSL only")

    signal = str(row.get("mobile_signal_strength", "")).strip()
    if signal in {"Moderate", "Weak", "No signal"}:
        reasons.append(f"{signal} mobile signal")

    location = str(row.get("location_classification", "")).strip()
    if location in {"Rural", "GIDA"}:
        reasons.append(location)

    distance = pd.to_numeric(row.get("distance_from_municipal_proper_km"), errors="coerce")
    if pd.notna(distance) and distance >= 15:
        reasons.append(f"{distance:.0f} km from town")

    enrollment = pd.to_numeric(row.get("total_enrollment"), errors="coerce")
    if pd.notna(enrollment) and enrollment > 0:
        reasons.append(f"{int(enrollment):,} learners")

    disruption = str(row.get("academic_disruption", "")).strip()
    if disruption == "Frequently":
        reasons.append("Frequent disruption")
    elif disruption == "Occasionally":
        reasons.append("Occasional disruption")

    if not reasons:
        return "Scored for Starlink based on overall site conditions"
    return "; ".join(reasons[:5])


def _fiber_basis(row: pd.Series) -> str:
    reasons: list[str] = []

    wired_isp = str(row.get("wired_isp_availability", "")).strip()
    if wired_isp == "Fiber available":
        reasons.append("Fiber feasible in area")
    elif wired_isp == "DSL available":
        reasons.append("Wired ISP path available")

    if str(row.get("isp_subscribed", "")).strip() == "No":
        reasons.append("Not subscribed")

    stability = str(row.get("connection_stability", "")).strip()
    if stability in {"Unstable", "Very slow"}:
        reasons.append(stability)

    speed = pd.to_numeric(row.get("average_speed_mbps"), errors="coerce")
    if pd.notna(speed) and 0 < speed < 10:
        reasons.append(f"{speed:.0f} Mbps")

    enrollment = pd.to_numeric(row.get("total_enrollment"), errors="coerce")
    if pd.notna(enrollment) and enrollment > 0:
        reasons.append(f"{int(enrollment):,} learners")

    disruption = str(row.get("academic_disruption", "")).strip()
    if disruption == "Frequently":
        reasons.append("Frequent disruption")
    elif disruption == "Occasionally":
        reasons.append("Occasional disruption")

    if not reasons:
        return "Scored for Fiber based on overall site conditions"
    return "; ".join(reasons[:5])


def build_priority_recommendations(scored_df: pd.DataFrame, technology: str) -> pd.DataFrame:
    technology_key = technology.lower()
    eligible_column = f"{technology_key}_eligible"
    score_column = f"{technology_key}_score"

    recommendations = scored_df[
        scored_df[eligible_column]
        & (scored_df["deployment_recommendation"] == technology)
    ].copy()

    if recommendations.empty:
        return recommendations

    recommendations["total_enrollment_numeric"] = _numeric_series(
        recommendations, "total_enrollment"
    )
    recommendations["distance_numeric"] = _numeric_series(
        recommendations, "distance_from_municipal_proper_km"
    )
    recommendations["speed_numeric"] = _numeric_series(
        recommendations, "average_speed_mbps"
    )

    if technology == "Starlink":
        sort_columns = [score_column, "total_enrollment_numeric", "distance_numeric", "school_name"]
        sort_order = [False, False, False, True]
        recommendations["recommendation_basis"] = recommendations.apply(_starlink_basis, axis=1)
    else:
        sort_columns = [score_column, "total_enrollment_numeric", "speed_numeric", "school_name"]
        sort_order = [False, False, True, True]
        recommendations["recommendation_basis"] = recommendations.apply(_fiber_basis, axis=1)

    recommendations = recommendations.sort_values(sort_columns, ascending=sort_order).reset_index(
        drop=True
    )
    recommendations.insert(0, "recommendation_rank", recommendations.index + 1)
    return recommendations


def build_excluded_schools(scored_df: pd.DataFrame, technology: str) -> pd.DataFrame:
    technology_key = technology.lower()
    eligible_column = f"{technology_key}_eligible"

    excluded = scored_df[
        (~scored_df[eligible_column])
        | (scored_df["deployment_recommendation"] != technology)
    ].copy()
    if excluded.empty:
        return excluded

    excluded["exclusion_reason"] = excluded.apply(
        lambda row: row["recommendation_reason"]
        if row["deployment_recommendation"] != technology
        else "Not eligible for deployment because power or installation readiness is incomplete",
        axis=1,
    )
    return excluded.sort_values(["deployment_recommendation", "school_name"])


def display_columns_for(technology: str) -> list[str]:
    if technology == "Starlink":
        return [
            "recommendation_rank",
            "school_name",
            "school_id",
            "municipality",
            "barangay",
            "total_enrollment",
            "starlink_score",
            "starlink_priority_band",
            "wired_isp_availability",
            "mobile_signal_strength",
            "location_classification",
            "distance_from_municipal_proper_km",
            "academic_disruption",
            "recommendation_basis",
        ]

    return [
        "recommendation_rank",
        "school_name",
        "school_id",
        "municipality",
        "barangay",
        "total_enrollment",
        "fiber_score",
        "fiber_priority_band",
        "wired_isp_availability",
        "isp_subscribed",
        "connection_stability",
        "average_speed_mbps",
        "academic_disruption",
        "recommendation_basis",
    ]


def export_columns_for(technology: str) -> list[str]:
    if technology == "Starlink":
        return [
            "recommendation_rank",
            "school_name",
            "school_id",
            "municipality",
            "barangay",
            "school_level",
            "total_enrollment",
            "starlink_score",
            "starlink_priority_band",
            "wired_isp_availability",
            "mobile_signal_strength",
            "mobile_data_reliance",
            "location_classification",
            "distance_from_municipal_proper_km",
            "site_accessibility",
            "electricity_status",
            "secured_installation_area",
            "academic_disruption",
            "recommendation_basis",
            "starlink_score_details",
            "recommendation_reason",
        ]

    return [
        "recommendation_rank",
        "school_name",
        "school_id",
        "municipality",
        "barangay",
        "school_level",
        "total_enrollment",
        "fiber_score",
        "fiber_priority_band",
        "wired_isp_availability",
        "isp_subscribed",
        "connection_stability",
        "average_speed_mbps",
        "mobile_data_reliance",
        "location_classification",
        "distance_from_municipal_proper_km",
        "site_accessibility",
        "electricity_status",
        "secured_installation_area",
        "academic_disruption",
        "recommendation_basis",
        "fiber_score_details",
        "recommendation_reason",
    ]


st.title("DICT Connectivity Prioritization Interface")
st.write(
    "Upload your Google Form CSV and switch between Starlink and Fiber prioritization using the "
    "same scored dataset."
)
st.caption(
    "The ranking uses the same scoring logic for both deployment tracks: separate ISP and mobile "
    "data inputs, higher weight for larger student populations, and readiness checks for deployment."
)

with st.expander("Survey purpose and disclaimer", expanded=False):
    st.write(
        "This survey compiles public schools under DepEd in the province of Aklan and assesses "
        "their current connectivity status. The results support DICT planning, deployment, and "
        "service improvement activities."
    )
    st.write(
        "All information collected should be accurate and complete. Responses are intended only "
        "for official assessment, planning, and implementation related to DICT connectivity "
        "initiatives and will be handled with appropriate confidentiality."
    )

tab_prioritization, tab_form, tab_reference = st.tabs(
    ["Upload and Rank Priorities", "Assessment Form", "Questionnaire and Scoring"]
)

with tab_prioritization:
    st.subheader("Upload Google Form CSV")
    st.write(
        "Use this tab for your existing survey data. Upload once, then toggle between the "
        "Starlink and Fiber recommendation views."
    )

    template_csv = blank_template_dataframe().to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download blank CSV template",
        data=template_csv,
        file_name="priority_survey_template.csv",
        mime="text/csv",
    )

    uploaded_file = st.file_uploader("Upload survey CSV", type=["csv"], key="priority_csv")

    analysis_df = None
    source_label = ""
    if uploaded_file is not None:
        analysis_df = pd.read_csv(uploaded_file, dtype=str)
        source_label = "uploaded Google Form CSV"
    elif not st.session_state.session_responses.empty:
        analysis_df = st.session_state.session_responses[FIELD_ORDER].copy()
        source_label = "current session responses"

    if analysis_df is None:
        st.info("Upload a CSV file to generate the Starlink or Fiber recommendation list.")
    else:
        prioritization_mode = st.radio(
            "Prioritization mode",
            ["Starlink", "Fiber"],
            horizontal=True,
        )

        try:
            scored_df = score_dataframe(analysis_df)
        except ValueError as error:
            st.error(str(error))
            st.write("Expected questionnaire fields:")
            st.dataframe(questionnaire_dataframe(), use_container_width=True, hide_index=True)
        else:
            technology_key = prioritization_mode.lower()
            score_column = f"{technology_key}_score"
            band_column = f"{technology_key}_priority_band"

            recommendation_df = build_priority_recommendations(scored_df, prioritization_mode)
            excluded_df = build_excluded_schools(scored_df, prioritization_mode)

            st.success(
                f"Loaded {len(scored_df)} schools from {source_label}. Showing {prioritization_mode} prioritization."
            )

            metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
            metric_col1.metric("Schools scored", len(scored_df))
            metric_col2.metric(f"Recommended for {prioritization_mode}", len(recommendation_df))
            metric_col3.metric(
                f"High-priority {prioritization_mode}",
                int((recommendation_df[band_column] == "High").sum()) if not recommendation_df.empty else 0,
            )
            metric_col4.metric(
                "Learners covered",
                f"{int(_numeric_series(recommendation_df, 'total_enrollment').sum()):,}" if not recommendation_df.empty else "0",
            )

            if recommendation_df.empty:
                st.warning(
                    f"No schools were recommended for {prioritization_mode} from this dataset under the current scoring and readiness rules."
                )
            else:
                filter_col1, filter_col2, filter_col3 = st.columns(3)
                with filter_col1:
                    municipality_options = sorted(
                        [
                            value
                            for value in recommendation_df["municipality"].dropna().unique()
                            if str(value).strip()
                        ]
                    )
                    selected_municipalities = st.multiselect(
                        "Filter by municipality",
                        municipality_options,
                    )
                with filter_col2:
                    band_options = ["High", "Medium", "Low", "Monitor"]
                    selected_bands = st.multiselect(
                        "Filter by priority band",
                        band_options,
                        default=["High", "Medium", "Low", "Monitor"],
                    )
                with filter_col3:
                    top_n = st.slider(
                        "Show top schools",
                        min_value=5,
                        max_value=max(5, min(len(recommendation_df), 100)),
                        value=min(20, max(5, len(recommendation_df))),
                    )

                filtered_df = recommendation_df.copy()
                if selected_municipalities:
                    filtered_df = filtered_df[filtered_df["municipality"].isin(selected_municipalities)]
                if selected_bands:
                    filtered_df = filtered_df[filtered_df[band_column].isin(selected_bands)]

                display_df = filtered_df.head(top_n).copy()

                st.markdown(f"### {prioritization_mode} priority recommendation list")
                st.dataframe(
                    display_df[display_columns_for(prioritization_mode)],
                    use_container_width=True,
                    hide_index=True,
                )

                if not display_df.empty:
                    st.bar_chart(display_df.set_index("school_name")[[score_column]])

                recommendation_export = filtered_df[export_columns_for(prioritization_mode)].to_csv(
                    index=False
                ).encode("utf-8")
                st.download_button(
                    f"Download {prioritization_mode} recommendation list",
                    data=recommendation_export,
                    file_name=f"{technology_key}_priority_recommendations.csv",
                    mime="text/csv",
                )

                municipality_summary = (
                    filtered_df.groupby("municipality", dropna=False)
                    .agg(
                        recommended_schools=("school_name", "count"),
                        total_learners=("total_enrollment_numeric", "sum"),
                        average_score=(score_column, "mean"),
                    )
                    .round(2)
                    .reset_index()
                    .sort_values(["average_score", "total_learners"], ascending=False)
                )

                st.markdown(f"### Municipality summary for {prioritization_mode}")
                st.dataframe(municipality_summary, use_container_width=True, hide_index=True)

            with st.expander(f"Schools not recommended for {prioritization_mode}", expanded=False):
                if excluded_df.empty:
                    st.write(f"All scored schools were recommended for {prioritization_mode}.")
                else:
                    st.dataframe(
                        excluded_df[
                            [
                                "school_name",
                                "municipality",
                                "starlink_score",
                                "fiber_score",
                                "deployment_recommendation",
                                "starlink_eligible",
                                "fiber_eligible",
                                "exclusion_reason",
                            ]
                        ],
                        use_container_width=True,
                        hide_index=True,
                    )

            with st.expander("Full scored dataset", expanded=False):
                st.dataframe(scored_df, use_container_width=True)
                scored_export = scored_df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "Download full scored dataset",
                    data=scored_export,
                    file_name="scored_school_priorities.csv",
                    mime="text/csv",
                )

with tab_form:
    st.subheader("Manual single-school assessment")
    st.write(
        "Use this if you want to score one school manually and add it to the current session. "
        "The upload tab is still the main workflow for your existing Google Form CSV."
    )

    with st.form("school_assessment_form"):
        st.markdown("### 1. School Profile")
        col1, col2 = st.columns(2)
        with col1:
            school_name = st.text_input("School Name")
            school_id = st.text_input("DepEd School ID")
            municipality = st.selectbox("Municipality", AKLAN_MUNICIPALITIES)
        with col2:
            barangay = st.text_input("Barangay")
            school_level = st.selectbox("School Level", SCHOOL_LEVEL_OPTIONS)
            total_enrollment = st.number_input(
                "Total Enrollment",
                min_value=0,
                step=1,
                value=0,
            )

        st.markdown("### 2. Wired Internet Status")
        col1, col2 = st.columns(2)
        with col1:
            wired_isp_availability = st.selectbox(
                "Wired ISP availability",
                WIRED_ISP_OPTIONS,
            )
            wired_subscription_disabled = wired_isp_availability == "No wired ISP available"
            isp_subscribed = st.selectbox(
                "School currently subscribed to a wired ISP",
                YES_NO_OPTIONS,
                disabled=wired_subscription_disabled,
            )
            if wired_subscription_disabled:
                isp_subscribed = "No"
        with col2:
            stability_disabled = isp_subscribed != "Yes"
            connection_stability = st.selectbox(
                "Current wired connection stability",
                CONNECTION_STABILITY_OPTIONS,
                index=3 if stability_disabled else 0,
                disabled=stability_disabled,
            )
            average_speed_mbps = st.number_input(
                "Average wired internet speed (Mbps)",
                min_value=0.0,
                step=1.0,
                value=0.0,
                disabled=stability_disabled,
            )
            if stability_disabled:
                connection_stability = "Not applicable"
                average_speed_mbps = 0.0

        st.markdown("### 3. Mobile Data Connectivity")
        col1, col2 = st.columns(2)
        with col1:
            mobile_signal_strength = st.selectbox(
                "Mobile signal strength inside campus",
                MOBILE_SIGNAL_OPTIONS,
            )
        with col2:
            mobile_data_reliance = st.selectbox(
                "Teachers/students relying on personal mobile data for online tasks",
                MOBILE_DATA_RELIANCE_OPTIONS,
            )

        st.markdown("### 4. Location and Accessibility")
        col1, col2, col3 = st.columns(3)
        with col1:
            location_classification = st.selectbox(
                "Location classification",
                LOCATION_OPTIONS,
            )
        with col2:
            distance_from_municipal_proper_km = st.number_input(
                "Distance from municipal proper (km)",
                min_value=0.0,
                step=0.5,
                value=0.0,
            )
        with col3:
            site_accessibility = st.selectbox(
                "Site accessibility",
                ACCESSIBILITY_OPTIONS,
            )

        st.markdown("### 5. Infrastructure Readiness")
        col1, col2 = st.columns(2)
        with col1:
            electricity_status = st.selectbox(
                "Electricity status",
                ELECTRICITY_OPTIONS,
            )
        with col2:
            secured_installation_area = st.selectbox(
                "Secured installation area available",
                YES_NO_OPTIONS,
            )

        st.markdown("### 6. Educational Need")
        academic_disruption = st.selectbox(
            "Academic disruption due to connectivity issues",
            ACADEMIC_DISRUPTION_OPTIONS,
        )

        submitted = st.form_submit_button("Score this school")

    if submitted:
        record = {
            "school_name": school_name,
            "school_id": school_id,
            "municipality": municipality,
            "barangay": barangay,
            "school_level": school_level,
            "total_enrollment": total_enrollment,
            "wired_isp_availability": wired_isp_availability,
            "isp_subscribed": isp_subscribed,
            "connection_stability": connection_stability,
            "average_speed_mbps": average_speed_mbps,
            "mobile_signal_strength": mobile_signal_strength,
            "mobile_data_reliance": mobile_data_reliance,
            "location_classification": location_classification,
            "distance_from_municipal_proper_km": distance_from_municipal_proper_km,
            "site_accessibility": site_accessibility,
            "electricity_status": electricity_status,
            "secured_installation_area": secured_installation_area,
            "academic_disruption": academic_disruption,
        }

        missing_fields = []
        for field in ["school_name", "school_id", "barangay"]:
            if not str(record.get(field, "")).strip():
                missing_fields.append(field.replace("_", " ").title())
        if missing_fields:
            st.error(f"Please complete the required text fields: {', '.join(missing_fields)}.")
        else:
            result = score_record(record)
            export_row = build_export_row(record)
            st.session_state.session_responses = pd.concat(
                [st.session_state.session_responses, pd.DataFrame([export_row])],
                ignore_index=True,
            )

            metric_col1, metric_col2, metric_col3 = st.columns(3)
            metric_col1.metric("Starlink score", result["starlink_score"])
            metric_col2.metric("Fiber score", result["fiber_score"])
            metric_col3.metric("Recommendation", result["deployment_recommendation"])

            st.info(result["recommendation_reason"])
            detail_col1, detail_col2 = st.columns(2)
            with detail_col1:
                st.write(f"Starlink priority band: **{result['starlink_priority_band']}**")
                st.dataframe(
                    pd.DataFrame(result["starlink_breakdown"]),
                    use_container_width=True,
                    hide_index=True,
                )
            with detail_col2:
                st.write(f"Fiber priority band: **{result['fiber_priority_band']}**")
                st.dataframe(
                    pd.DataFrame(result["fiber_breakdown"]),
                    use_container_width=True,
                    hide_index=True,
                )

    if not st.session_state.session_responses.empty:
        st.markdown("### Current session responses")
        st.dataframe(st.session_state.session_responses, use_container_width=True)
        session_export = st.session_state.session_responses.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download session responses",
            data=session_export,
            file_name="aklan_school_priority_assessments.csv",
            mime="text/csv",
        )

with tab_reference:
    st.subheader("Questionnaire and scoring reference")
    st.write(
        "These are the expected fields and scoring matrices used by the upload-and-rank workflow."
    )
    st.dataframe(questionnaire_dataframe(), use_container_width=True, hide_index=True)

    score_col1, score_col2 = st.columns(2)
    with score_col1:
        st.markdown("### Starlink scoring matrix")
        st.dataframe(
            scoring_matrix_dataframe("starlink"),
            use_container_width=True,
            hide_index=True,
        )
    with score_col2:
        st.markdown("### Fiber scoring matrix")
        st.dataframe(
            scoring_matrix_dataframe("fiber"),
            use_container_width=True,
            hide_index=True,
        )

    st.caption(
        "Enrollment carries stronger weight in both scoring models so larger student populations "
        "rise higher in the final priority ranking."
    )
