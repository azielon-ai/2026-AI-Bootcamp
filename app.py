import streamlit as st
from ollama import Client
import json

# -----------------------------
# PAGE SETTINGS
# -----------------------------
st.set_page_config(
    page_title="PackPal AI",
    page_icon="🎒",
    layout="centered"
)

# -----------------------------
# CONNECT TO OLLAMA CLOUD API
# -----------------------------
# The API key is stored in .streamlit/secrets.toml locally
# and in Streamlit Community Cloud Secrets after deployment.

try:
    api_key = st.secrets["OLLAMA_API_KEY"]
except Exception:
    st.error(
        "OLLAMA_API_KEY was not found. "
        "Add it to .streamlit/secrets.toml locally or to Streamlit Cloud Secrets."
    )
    st.stop()

# Safe debug message: only shows the first 4 characters.
print(f"Using Ollama API key: {api_key[:4]}{'*' * max(len(api_key) - 4, 0)}")

client = Client(
    host="https://ollama.com",
    headers={
        "Authorization": f"Bearer {api_key}"
    }
)

# -----------------------------
# MOBILE-APP STYLING
# (this is what makes a normal Streamlit page look like a phone screen)
# -----------------------------
st.markdown("""
<style>
    .block-container{ max-width:430px; padding-top:1.2rem; padding-bottom:2rem; }
    #MainMenu, footer, header{ visibility:hidden; }

    .ppl-brand{ display:flex; align-items:center; gap:10px; margin-bottom:2px; }
    .ppl-brand .mark{
        width:38px;height:38px;border-radius:10px;background:#33459E;color:#fff;
        display:flex;align-items:center;justify-content:center;font-size:19px;
        box-shadow:0 3px 0 #232F73;
    }
    .ppl-brand h1{ font-size:21px; margin:0; color:#20263A; }
    .ppl-sub{ font-family:monospace; font-size:11px; color:#5A5F72; letter-spacing:.06em;
               text-transform:uppercase; margin:2px 0 14px 48px; }

    .ppl-dots{ display:flex; gap:8px; margin:0 0 18px 48px; }
    .ppl-dot{ width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;
               font-family:monospace;font-size:11px;border:2px solid #D9D0BC;color:#5A5F72;background:#EFE9DA; }
    .ppl-dot.on{ background:#33459E;border-color:#232F73;color:#fff;font-weight:700; }

    .ppl-card{
        background:#EFE9DA;border:2px dashed #D9D0BC;border-radius:14px;
        padding:14px 14px 6px;margin-bottom:14px;
    }
    .ppl-tag{
        display:inline-flex;font-family:monospace;font-size:10.5px;text-transform:uppercase;
        color:#232F73;background:#fff;border:1.4px solid #33459E;border-radius:20px;
        padding:3px 10px;margin-bottom:8px;letter-spacing:.06em;
    }
    .ppl-tag.warn{ color:#E15B4B; border-color:#E15B4B; }

    div.stButton > button{
        background:#F0AC1F !important; color:#20263A !important; border:none !important;
        border-radius:16px !important; font-weight:700 !important; box-shadow:0 4px 0 #C8880F !important;
        padding:12px !important;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------
# SCREEN STATE
# -----------------------------
if "screen" not in st.session_state:
    st.session_state.screen = 1
if "checklist" not in st.session_state:
    st.session_state.checklist = None
if "error" not in st.session_state:
    st.session_state.error = None


def brand_header(subtitle):
    st.markdown(f"""
    <div class="ppl-brand"><div class="mark">🎒</div><h1>PackPal</h1></div>
    <div class="ppl-sub">{subtitle}</div>
    <div class="ppl-dots">
        <div class="ppl-dot {'on' if st.session_state.screen==1 else ''}">1</div>
        <div class="ppl-dot {'on' if st.session_state.screen==2 else ''}">2</div>
        <div class="ppl-dot {'on' if st.session_state.screen==3 else ''}">3</div>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# SCREEN 1 — INPUT
# =====================================================
if st.session_state.screen == 1:

    brand_header("Screen 1 · Tell it about tomorrow")

    st.markdown('<div class="ppl-card"><span class="ppl-tag">📚 Classes</span>', unsafe_allow_html=True)
    classes = st.text_input("Tomorrow's classes", placeholder="Math, Biology, English...", label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="ppl-card"><span class="ppl-tag">📝 Due tomorrow</span>', unsafe_allow_html=True)
    assignments = st.text_area("Assignments / tests", placeholder="Algebra Worksheet 4...", label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="ppl-card"><span class="ppl-tag">⚽ After school</span>', unsafe_allow_html=True)
    activities = st.text_input("Activities", placeholder="Soccer Practice", label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="ppl-card"><span class="ppl-tag">📌 Don\'t forget</span>', unsafe_allow_html=True)
    notes = st.text_area("Special notes", placeholder="Bring permission slip...", label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    if st.button("🤖 Zip It Up →", use_container_width=True):
        if not (classes or assignments or activities or notes):
            st.warning("Please enter some school information.")
        else:
            st.session_state.classes = classes
            st.session_state.assignments = assignments
            st.session_state.activities = activities
            st.session_state.notes = notes
            st.session_state.screen = 2
            st.rerun()


# =====================================================
# SCREEN 2 — LOADING (calls Ollama Cloud API here, synchronously)
# =====================================================
elif st.session_state.screen == 2:

    brand_header("Screen 2 · PackPal is thinking")

    st.markdown("""
    <div style="text-align:center;padding:30px 0;">
        <div style="font-size:48px;">🎒</div>
        <div style="font-family:monospace;font-size:11px;color:#5A5F72;letter-spacing:.06em;margin-top:8px;">
            SORTING CLASSES · ASSIGNMENTS · GEAR
        </div>
    </div>
    """, unsafe_allow_html=True)

    student_info = f"""
Classes:
{st.session_state.classes}

Assignments:
{st.session_state.assignments}

Activities:
{st.session_state.activities}

Special Notes:
{st.session_state.notes}
"""

    prompt = f"""
You are PackPal, an intelligent backpack assistant.

Your goal is to help students prepare for school tomorrow.

Rules:

- Think like an organized student.
- Only recommend school-related items.
- Do not invent unrelated items.
- Every category must contain ONLY a list of strings.
- If something is uncertain, place it under items_to_confirm.
- Return ONLY valid JSON.

Return exactly this format:

{{
"must_pack": [],
"to_complete": [],
"activity_items": [],
"prepare_tonight": [],
"items_to_confirm": []
}}

Student Information:

{student_info}
"""

    with st.spinner("PackPal is thinking..."):
        result = None
        cleaned_result = ""

        checklist_schema = {
            "type": "object",
            "properties": {
                "must_pack": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "to_complete": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "activity_items": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "prepare_tonight": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "items_to_confirm": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            },
            "required": [
                "must_pack",
                "to_complete",
                "activity_items",
                "prepare_tonight",
                "items_to_confirm"
            ],
            "additionalProperties": False
        }

        try:
            response = client.chat(
                model="gpt-oss:120b",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are PackPal, an AI backpack organizer for students. "
                            "Use only the student's information. "
                            "Return the checklist in the required JSON structure."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                format=checklist_schema,
                stream=False,
                options={
                    "temperature": 0
                }
            )

            result = response["message"]["content"]
            cleaned_result = result.strip()

            print("RAW RESPONSE:")
            print(repr(result))

            st.session_state.checklist = json.loads(cleaned_result)
            st.session_state.error = None
            st.session_state.screen = 3

        except json.JSONDecodeError:
            st.session_state.error = "AI did not return valid JSON."
            st.session_state.raw_result = cleaned_result
            st.session_state.screen = 3

        except Exception as e:
            st.session_state.error = f"Unable to connect to Ollama Cloud: {e}"
            st.session_state.screen = 3

    st.rerun()


# =====================================================
# SCREEN 3 — RESULTS
# =====================================================
elif st.session_state.screen == 3:

    brand_header("Screen 3 · Your packed pockets")

    if st.session_state.error:
        st.markdown(f'<div class="ppl-card"><span class="ppl-tag warn">❌ Problem</span>'
                     f'<p>{st.session_state.error}</p></div>', unsafe_allow_html=True)
        if "raw_result" in st.session_state:
            with st.expander("Raw AI response"):
                st.code(st.session_state.raw_result)
    else:
        checklist = st.session_state.checklist

        sections = [
            ("🎒 Must pack", "must_pack", True),
            ("✅ To complete", "to_complete", False),
            ("⚽ Activity items", "activity_items", True),
            ("🌙 Prepare tonight", "prepare_tonight", True),
            ("❓ Items to confirm", "items_to_confirm", None),
        ]

        for label, key, checkbox in sections:
            st.markdown(f'<div class="ppl-card"><span class="ppl-tag">{label}</span>', unsafe_allow_html=True)
            for item in checklist.get(key, []):
                if checkbox is True:
                    st.checkbox(item, key=f"{key}-{item}")
                elif checkbox is False:
                    st.write("✓", item)
                else:
                    st.write("•", item)
            st.markdown('</div>', unsafe_allow_html=True)

        with st.expander("📄 View raw JSON"):
            st.json(checklist)

    if st.button("↺ Start over", use_container_width=True):
        st.session_state.screen = 1
        st.session_state.checklist = None
        st.session_state.error = None
        st.rerun()
