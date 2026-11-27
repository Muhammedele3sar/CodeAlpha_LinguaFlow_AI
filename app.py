"""LinguaFlow AI - Enterprise Language Translation Application.

Built with Python 3.13, Streamlit, and Translation API Providers.
CodeAlpha Artificial Intelligence Internship Submission.
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
from config.settings import (
    ASSETS_DIR,
    AUTO_DETECT_CODE,
    DEFAULT_PROVIDER,
    GOOGLE_API_KEY,
    MAX_INPUT_LENGTH,
    MYMEMORY_EMAIL,
    PROVIDER_GOOGLE,
    PROVIDER_MOCK,
    PROVIDER_MYMEMORY,
)
from services.api_provider import (
    AuthenticationError,
    GoogleCloudTranslationProvider,
    MockTranslationProvider,
    MyMemoryTranslationProvider,
    RateLimitExceededError,
    TranslationAPIError,
    TranslationResult,
)
from services.language_service import LanguageService
from services.translation_service import TranslationService
from utils.history_manager import HistoryManager
from utils.validators import ValidationError

# Page Configuration
st.set_page_config(
    page_title="LinguaFlow AI | Intelligent Language Translation",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load Custom CSS
css_file = ASSETS_DIR / "styles.css"
if css_file.exists():
    with open(css_file, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


# Initialize Session State
def init_session_state() -> None:
    """Initialize persistent session variables."""
    if "input_text" not in st.session_state:
        st.session_state.input_text = ""
    if "translation_result" not in st.session_state:
        st.session_state.translation_result = None
    if "source_lang_select" not in st.session_state:
        st.session_state.source_lang_select = AUTO_DETECT_CODE
    if "target_lang_select" not in st.session_state:
        st.session_state.target_lang_select = "ar"
    if "active_provider_key" not in st.session_state:
        st.session_state.active_provider_key = DEFAULT_PROVIDER
    if "custom_google_key" not in st.session_state:
        st.session_state.custom_google_key = GOOGLE_API_KEY


@st.cache_resource
def get_history_manager() -> HistoryManager:
    """Cached HistoryManager instance."""
    return HistoryManager()


def resolve_provider(provider_type: str, google_key: str) -> TranslationService:
    """Instantiate TranslationService with selected provider."""
    hist_mgr = get_history_manager()
    if provider_type == PROVIDER_GOOGLE:
        provider = GoogleCloudTranslationProvider(api_key=google_key)
    elif provider_type == PROVIDER_MOCK:
        provider = MockTranslationProvider()
    else:
        provider = MyMemoryTranslationProvider(email=MYMEMORY_EMAIL)

    return TranslationService(provider=provider, history_manager=hist_mgr)


def render_sidebar():
    """Render sidebar controls and provider configuration."""
    with st.sidebar:
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                <span style="font-size: 2rem;">🌐</span>
                <span style="font-size: 1.4rem; font-weight: 700;">LinguaFlow AI</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption("CodeAlpha AI Internship — Language Translation Engine")
        st.markdown("---")

        st.subheader("⚙️ API Provider Configuration")
        provider_options = {
            PROVIDER_MYMEMORY: "MyMemory API (Free Public Tier)",
            PROVIDER_GOOGLE: "Google Cloud Translation API (Cloud v2)",
            PROVIDER_MOCK: "Simulated Mock Provider (Offline / Testing)",
        }

        selected_provider = st.selectbox(
            "Translation Provider",
            options=list(provider_options.keys()),
            format_func=lambda k: provider_options[k],
            index=list(provider_options.keys()).index(st.session_state.active_provider_key),
        )
        st.session_state.active_provider_key = selected_provider

        # Provider Status Badge
        if selected_provider == PROVIDER_GOOGLE:
            google_key_input = st.text_input(
                "Google Cloud API Key",
                value=st.session_state.custom_google_key,
                type="password",
                help="Enter your Google Cloud Translation API Key. Stored only in session memory.",
            )
            st.session_state.custom_google_key = google_key_input
            if not google_key_input:
                st.warning("⚠️ Google Cloud API key required. Add key or switch to MyMemory / Mock.")
            else:
                st.markdown('<span class="badge badge-live">🟢 Google API Configured</span>', unsafe_allow_html=True)

        elif selected_provider == PROVIDER_MYMEMORY:
            st.markdown(
                '<span class="badge badge-live">🟢 Free REST API Active</span>',
                unsafe_allow_html=True,
            )
            st.caption("Supports up to 5,000 characters per query with automatic language detection.")
        else:
            st.markdown(
                '<span class="badge badge-mock">🟠 Local Mock Mode Active</span>',
                unsafe_allow_html=True,
            )
            st.caption("Deterministic offline translation without external network calls.")

        st.markdown("---")
        st.subheader("📚 Quick Sample Phrases")
        sample_phrases = [
            ("English to Arabic", "Artificial Intelligence is transforming modern industries rapidly.", "en", "ar"),
            ("English to French", "Welcome to the language translation application.", "en", "fr"),
            ("Spanish to English", "El conocimiento es poder y la práctica hace al maestro.", "es", "en"),
            ("Auto to German", "Good morning! I would like to learn natural language processing.", "auto", "de"),
        ]

        for label, phrase, s_code, t_code in sample_phrases:
            if st.button(f"👉 {label}", use_container_width=True):
                st.session_state.input_text = phrase
                st.session_state.source_lang_select = s_code
                st.session_state.target_lang_select = t_code
                st.session_state.translation_result = None
                st.rerun()

        st.markdown("---")
        st.caption("Internship Period: Nov 10 – Dec 10, 2026")


def render_translation_interface(translation_service: TranslationService):
    """Render main interactive translation workspace."""
    # Header Banner
    st.markdown(
        """
        <div class="lingua-header">
            <div class="lingua-title"><span>🌐</span> LinguaFlow AI Studio</div>
            <div class="lingua-subtitle">
                Enterprise Multi-Language Translation Platform powered by RESTful Translation APIs & Provider Abstraction
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Language Selection Controls
    src_options = LanguageService.get_source_language_options()
    tgt_options = LanguageService.get_target_language_options()

    col_src_select, col_swap, col_tgt_select = st.columns([5, 1, 5])

    with col_src_select:
        source_keys = list(src_options.keys())
        src_idx = source_keys.index(st.session_state.source_lang_select) if st.session_state.source_lang_select in source_keys else 0
        selected_source = st.selectbox(
            "Source Language",
            options=source_keys,
            format_func=lambda k: src_options[k],
            index=src_idx,
            key="source_lang_dropdown",
        )
        st.session_state.source_lang_select = selected_source

    with col_swap:
        st.write("")
        st.write("")
        if st.button("⇄", help="Swap Source and Target Languages", use_container_width=True):
            if st.session_state.source_lang_select != AUTO_DETECT_CODE:
                prev_src = st.session_state.source_lang_select
                st.session_state.source_lang_select = st.session_state.target_lang_select
                st.session_state.target_lang_select = prev_src
                st.session_state.translation_result = None
                st.rerun()

    with col_tgt_select:
        tgt_keys = list(tgt_options.keys())
        tgt_idx = tgt_keys.index(st.session_state.target_lang_select) if st.session_state.target_lang_select in tgt_keys else 0
        selected_target = st.selectbox(
            "Target Language",
            options=tgt_keys,
            format_func=lambda k: tgt_options[k],
            index=tgt_idx,
            key="target_lang_dropdown",
        )
        st.session_state.target_lang_select = selected_target

    # Text Input & Translation Output Columns
    col_input, col_output = st.columns(2)

    with col_input:
        st.subheader("Source Text")
        user_text = st.text_area(
            "Enter text to translate:",
            value=st.session_state.input_text,
            height=220,
            placeholder="Type or paste your text here (e.g. 'Hello, how can I help you today?')...",
            label_visibility="collapsed",
        )
        st.session_state.input_text = user_text

        # Character Counter and Action Buttons
        char_count = len(user_text)
        count_color = "red" if char_count > MAX_INPUT_LENGTH else "gray"
        st.markdown(
            f"<div style='text-align: right; color: {count_color}; font-size: 0.85rem; margin-top: -8px; margin-bottom: 12px;'>"
            f"{char_count} / {MAX_INPUT_LENGTH} characters</div>",
            unsafe_allow_html=True,
        )

        col_b1, col_b2 = st.columns([2, 1])
        with col_b1:
            translate_btn = st.button("🚀 Translate Now", type="primary", use_container_width=True)
        with col_b2:
            clear_btn = st.button("🗑️ Clear", use_container_width=True)

        if clear_btn:
            st.session_state.input_text = ""
            st.session_state.translation_result = None
            st.rerun()

    with col_output:
        st.subheader("Translation Result")
        result_container = st.container()

        # Handle Translation Trigger
        if translate_btn:
            try:
                with st.spinner("Connecting to translation provider and processing text..."):
                    result: TranslationResult = translation_service.translate_and_record(
                        text=user_text,
                        target_lang=selected_target,
                        source_lang=selected_source,
                        save_history=True,
                    )
                    st.session_state.translation_result = result
            except ValidationError as ve:
                st.error(f"⚠️ Validation Error: {str(ve)}")
            except AuthenticationError as ae:
                st.error(f"🔑 Authentication Error: {str(ae)}")
            except RateLimitExceededError as rle:
                st.warning(f"⏳ Rate Limit Reached: {str(rle)}")
            except TranslationAPIError as te:
                st.error(f"❌ Translation API Error: {str(te)}")
            except Exception as e:
                st.error(f"🚨 Unexpected System Error: {str(e)}")

        # Render Active Translation Result
        curr_res: TranslationResult = st.session_state.translation_result
        with result_container:
            if curr_res:
                detected_badge = ""
                if curr_res.detected_language:
                    lang_label = LanguageService.get_language_name(curr_res.detected_language)
                    detected_badge = f'<span class="badge badge-detected">🔍 Detected Language: {lang_label}</span>'

                mock_badge = '<span class="badge badge-mock">🟠 Mock Simulated Output</span>' if curr_res.is_mock else '<span class="badge badge-live">🟢 Live API Result</span>'

                st.markdown(
                    f"""
                    <div style="display: flex; gap: 8px; margin-bottom: 8px; flex-wrap: wrap;">
                        {detected_badge}
                        {mock_badge}
                    </div>
                    <div class="translation-card">
                        <div class="output-text">{curr_res.translated_text}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                # Copy Translated Text Button / Code View
                st.text_area(
                    "Quick Copy Output:",
                    value=curr_res.translated_text,
                    height=70,
                    help="Select and copy (Ctrl+C) the translated text.",
                )
            else:
                st.markdown(
                    """
                    <div class="translation-card" style="display: flex; align-items: center; justify-content: center; color: #94A3B8;">
                        <div>Enter source text and click <b>Translate Now</b> to view results.</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def render_history_tab(history_manager: HistoryManager):
    """Render translation history log with individual deletion and clear options."""
    st.markdown("---")
    st.subheader("📜 Translation History")

    history_records = history_manager.get_all()

    if not history_records:
        st.info("No translations recorded yet. Translated queries will appear here automatically.")
        return

    col_h_info, col_h_clear = st.columns([4, 1])
    with col_h_info:
        st.caption(f"Showing {len(history_records)} saved translations (newest first).")
    with col_h_clear:
        if st.button("🗑️ Clear All History", use_container_width=True):
            history_manager.clear_all()
            st.rerun()

    for idx, item in enumerate(history_records):
        entry_id = item.get("id", f"entry_{idx}")
        src_label = LanguageService.get_language_name(item.get("source_lang", ""))
        tgt_label = LanguageService.get_language_name(item.get("target_lang", ""))
        timestamp = item.get("timestamp", "")
        mock_indicator = " (Mock)" if item.get("is_mock") else ""

        with st.expander(f"🕒 {timestamp} — {src_label} ➔ {tgt_label}{mock_indicator}", expanded=(idx == 0)):
            h_col1, h_col2 = st.columns([5, 1])
            with h_col1:
                st.markdown(f"**Original:** {item.get('source_text', '')}")
                st.markdown(f"**Translation:** {item.get('translated_text', '')}")
                st.caption(f"Provider: {item.get('provider', 'API')} | Characters: {item.get('char_count', 0)}")
            with h_col2:
                if st.button("❌ Delete", key=f"del_{entry_id}", use_container_width=True):
                    history_manager.delete_entry(entry_id)
                    st.rerun()


def main():
    """Main application lifecycle controller."""
    init_session_state()
    render_sidebar()

    translation_service = resolve_provider(
        st.session_state.active_provider_key,
        st.session_state.custom_google_key,
    )

    render_translation_interface(translation_service)
    render_history_tab(get_history_manager())


if __name__ == "__main__":
    main()
