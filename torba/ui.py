"""Streamlit interface for Torba.

Run from the repository root with ``streamlit run app.py``. Page config is
applied here, before any other Streamlit call.
"""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from torba.db import DatabaseNotFoundError, DatabaseReadError, load_catalog, search_pesticide
from torba.hazards import pictograms_for, translate_h_phrases, translate_p_phrases
from torba.i18n import LANGUAGES, soil_advice, soil_label, text_for
from torba.models import Pesticide
from torba.onssa import OnssaIndexError, OnssaUse, load_index, lookup_onssa
from torba.search import suggest_pesticide
from torba.soil import SoilColor, load_soil_colors
from torba.textutil import query_status, validate_report

_RTL = """
<style>
section.main, [data-testid="stMain"] {
  direction: rtl;
  text-align: right;
}
</style>
"""

_RISK_COLORS = {"HIGH": "red", "MEDIUM": "orange", "LOW": "green", "UNKNOWN": "gray"}


def main() -> None:
    """Draw the checker. This is the only function ``app.py`` calls."""
    st.set_page_config(page_title="Torba", page_icon="🌱", layout="centered")
    language = st.sidebar.selectbox("Language / اللغة / Langue", LANGUAGES)
    text = text_for(language)
    suffix = str(text["suffix"])
    if language == "العربية":
        st.markdown(_RTL, unsafe_allow_html=True)
    if "history" not in st.session_state:
        st.session_state.history = []

    st.markdown(
        f"<h1 style='text-align: center;'>{html.escape(str(text['title']))}</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<h3 style='text-align: center;'>{html.escape(str(text['subtitle']))}</h3>",
        unsafe_allow_html=True,
    )
    st.write(str(text["description"]))

    st.text_input(
        str(text["search"]),
        placeholder=str(text["search_placeholder"]),
        key="pesticide_query",
        type="search",
        max_chars=80,
    )
    st.pills(
        str(text["sample_label"]),
        _samples(text),
        key=f"sample_pick_{suffix or 'en'}",
        on_change=_apply_sample,
        args=(suffix,),
    )
    query = str(st.session_state.get("pesticide_query") or "")
    status = query_status(query)
    if status == "short":
        st.caption(str(text["query_too_short"]))
    elif status == "ok":
        resolved = _show_safety(query, text, suffix, language)
        _show_onssa(resolved or query, text, language)
    else:
        st.caption(str(text["onssa_use_search"]))

    _show_soil(text, language)
    _show_history(text)
    _show_share(text)
    st.divider()
    st.caption("Data sources: ONSSA | EU Pesticides Database | WHO | INRA")
    st.caption("Contact: [eai9698@outlook.com](mailto:eai9698@outlook.com)")


def _samples(text: dict[str, object]) -> list[str]:
    raw = text.get("samples")
    if isinstance(raw, list):
        return [str(item) for item in raw]
    return []


def _apply_sample(suffix: str) -> None:
    pick = st.session_state.get(f"sample_pick_{suffix or 'en'}")
    if isinstance(pick, str) and pick:
        st.session_state["pesticide_query"] = pick


def _remember(name: str) -> None:
    history: list[str] = st.session_state.history
    if name not in history:
        history.append(name)
        if len(history) > 5:
            del history[0]


def _recall(name: str) -> None:
    st.session_state["pesticide_query"] = name


def _show_safety(query: str, text: dict[str, object], suffix: str, language: str) -> str | None:
    """Show safety notes. Return the pesticide name that was displayed, if any."""
    try:
        found = search_pesticide(query)
        suggestion = None
        if found is None:
            names, brands = load_catalog()
            suggestion = suggest_pesticide(query, names, brands)
            if suggestion:
                found = search_pesticide(suggestion)
    except DatabaseNotFoundError:
        st.error(str(text["db_missing"]))
        return None
    except DatabaseReadError:
        st.error(str(text["db_error"]))
        return None

    if suggestion and found is not None:
        st.warning(str(text["did_you_mean"]).format(name=found.name.title()))
        st.button(
            found.name.title(),
            key="accept_suggestion",
            on_click=_recall,
            args=(found.name,),
        )
    if found is not None:
        _remember(found.name)
        _render_pesticide(found, text, suffix, language)
        return found.name

    st.info(str(text["not_found"]))
    st.write(str(text["not_found_hint"]))
    with st.expander(str(text["report_title"])):
        st.write(str(text["report_text"]))
        with st.form("missing_product"):
            missing_name = st.text_input(str(text["report_name"]))
            missing_chemical = st.text_input(str(text["report_chemical"]))
            submitted = st.form_submit_button(str(text["report_button"]))
        if submitted:
            error = validate_report(missing_name, missing_chemical)
            if error == "name_required":
                st.warning(str(text["report_need_name"]))
            elif error:
                st.warning(str(text["report_too_long"]))
            else:
                st.success(str(text["report_success"]))
    return None


def _render_pesticide(
    pesticide: Pesticide,
    text: dict[str, object],
    suffix: str,
    language: str,
) -> None:
    try:
        st.subheader(pesticide.name.title())
        if pesticide.brand_names:
            st.write(f"**{text['brand_names']}:** {pesticide.brand_names}")
        if pesticide.common_names:
            st.write(f"**{text['common_name']}:** {pesticide.common_names}")
        st.divider()
        level = pesticide.risk_level
        risk_key = f"risk_{level.lower()}"
        risk_label = str(text.get(risk_key, level))
        left, middle, right = st.columns(3)
        left.metric(str(text["risk"]), risk_label)
        middle.metric(
            str(text["morocco_label"]),
            str(text["banned_short"] if pesticide.is_banned else text["allowed_short"]),
        )
        symbols = pictograms_for(pesticide.h_codes)
        right.metric(str(text["hazards_label"]), str(len(symbols)) if symbols else "—")
        if symbols:
            with st.container(horizontal=True):
                for symbol in symbols:
                    st.badge(symbol.label(language), icon=symbol.emoji, color=symbol.color)
        if level == "HIGH":
            st.error(f"{text['risk']}: {risk_label}")
        elif level == "MEDIUM":
            st.warning(f"{text['risk']}: {risk_label}")
        elif level == "LOW":
            st.success(f"{text['risk']}: {risk_label}")
        else:
            st.info(f"{text['risk']}: {risk_label}")
        if pesticide.is_banned:
            st.error(str(text["banned"]))
        effects = pesticide.text("effects", suffix)
        if effects:
            st.write(f"**{text['effects']}:** {effects}")
        alternative = pesticide.text("alternative", suffix)
        if alternative:
            st.success(f"**{text['alternative']}:** {alternative}")
        safety_tip = pesticide.text("safety_tip", suffix)
        if safety_tip:
            st.info(f"**{text['safety_tip']}:** {safety_tip}")
        _bullet_list(str(text["h_statements"]), translate_h_phrases(pesticide.h_codes, language))
        _bullet_list(str(text["p_statements"]), translate_p_phrases(pesticide.p_codes, language))
        use_cases = pesticide.text("use_cases", suffix)
        if use_cases:
            st.write(f"**{text['typical_use']}:** {use_cases}")
        st.caption(str(text["data_source"]))
    except Exception:
        st.error(str(text["display_error"]))


def _bullet_list(title: str, lines: list[str]) -> None:
    if not lines:
        return
    st.write(f"**{title}:**")
    for line in lines:
        st.write(f"- {line}")


def _show_onssa(query: str, text: dict[str, object], language: str) -> None:
    del language  # column labels come from the selected copy, not from a second table
    st.divider()
    st.subheader(str(text["onssa_title"]))
    st.info(str(text["onssa_disclaimer"]))
    st.caption(str(text["onssa_liability"]))
    try:
        uses = load_index()
    except OnssaIndexError as exc:
        st.error(str(exc))
        return
    if not uses:
        st.info(str(text["onssa_missing"]))
        return
    found = lookup_onssa(uses, query)
    if found.fetched_at:
        st.caption(str(text["onssa_source"]).format(date=found.fetched_at))
    if not found.matches:
        st.warning(str(text["onssa_not_found"]))
        if found.suggestion:
            st.write(str(text["onssa_suggestion"]).format(name=found.suggestion))
        return
    st.success(
        str(text["onssa_found"]).format(products=found.product_count, uses=len(found.matches))
    )
    if found.truncated:
        st.caption(str(text["onssa_truncated"]))
    grouped: dict[str, list[OnssaUse]] = {}
    for use in found.matches:
        grouped.setdefault(use.product or use.active_substance, []).append(use)
    for product, rows in grouped.items():
        head = rows[0]
        st.markdown(f"**{html.escape(product)}**")
        details = [
            f"{text['col_active']}: {head.active_substance}" if head.active_substance else "",
            f"{text['col_concentration']}: {head.concentration}" if head.concentration else "",
            f"{text['col_formulation']}: {head.formulation}" if head.formulation else "",
            f"{text['col_holder']}: {head.holder}" if head.holder else "",
            f"{text['col_homologation']}: {head.homologation_number}" if head.homologation_number else "",
            f"{text['col_expiry']}: {head.expiry}" if head.expiry else "",
        ]
        st.caption(" · ".join(part for part in details if part))
        frame = pd.DataFrame(
            [
                {
                    str(text["col_crop"]): row.crop,
                    str(text["col_target"]): row.target,
                    str(text["col_dose"]): row.dose,
                    str(text["col_dar"]): row.dar,
                    str(text["col_applications"]): row.applications,
                }
                for row in rows
            ]
        )
        st.dataframe(frame, hide_index=True)


def _show_soil(text: dict[str, object], language: str) -> None:
    colors = load_soil_colors()
    if not colors:
        return
    st.divider()
    st.subheader(str(text["soil_title"]))
    names = list(colors)
    selected = st.selectbox(
        str(text["soil_prompt"]),
        names,
        index=None,
        placeholder=str(text["soil_prompt"]),
        format_func=lambda name: soil_label(language, str(name)),
    )
    if not selected:
        return
    color: SoilColor = colors[str(selected)]
    if color.hex_code:
        st.markdown(
            (
                f'<div style="background-color:{color.hex_code}; width:100%; height:50px; '
                'border-radius:8px; border:1px solid #ddd;"></div>'
            ),
            unsafe_allow_html=True,
        )
    st.write(f"**{text['soil_organic']}:** {color.organic_matter}%")
    st.write(
        f"**{text['soil_recommendation']}:** "
        f"{soil_advice(language, color.name, color.recommendation)}"
    )
    st.caption(str(text["soil_source"]))


def _show_history(text: dict[str, object]) -> None:
    history: list[str] = st.session_state.history
    if not history:
        return
    st.divider()
    st.write(f"**{text['recent_searches']}:**")
    with st.container(horizontal=True):
        for name in history:
            st.button(name.title(), key=f"history_{name}", on_click=_recall, args=(name,))


def _show_share(text: dict[str, object]) -> None:
    st.divider()
    if st.button(str(text["share"])):
        st.code("https://github.com/I1EA/torba", language="text")
        st.info(str(text["share_link"]))
