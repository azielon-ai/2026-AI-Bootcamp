import streamlit as st
from ollama import Client
import json
import html

# -----------------------------
# PAGE SETTINGS
# -----------------------------
# No emoji page icon: this avoids the small cartoon/pink backpack in the browser tab.
st.set_page_config(
    page_title="PackPal AI",
    layout="centered"
)

# -----------------------------
# CONNECT TO OLLAMA CLOUD API
# -----------------------------
try:
    api_key = st.secrets["OLLAMA_API_KEY"]
except Exception:
    st.error(
        "OLLAMA_API_KEY was not found. "
        "Add it to .streamlit/secrets.toml locally or to Streamlit Cloud Secrets."
    )
    st.stop()

print(f"Using Ollama API key: {api_key[:4]}{'*' * max(len(api_key) - 4, 0)}")

client = Client(
    host="https://ollama.com",
    headers={
        "Authorization": f"Bearer {api_key}"
    }
)

# -----------------------------
# SVG ICONS
# -----------------------------
def icon_svg(name, color="#13294B", size=22):
    icons = {
        "backpack": f'''
            <svg width="{size}" height="{size}" viewBox="0 0 24 24"
                 fill="none" stroke="{color}" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round">
                <path d="M7 8V6a5 5 0 0 1 10 0v2"/>
                <rect x="5" y="8" width="14" height="13" rx="3"/>
                <path d="M8 13h8"/>
                <path d="M8 13v5h8v-5"/>
                <path d="M5 11H3v6h2"/>
                <path d="M19 11h2v6h-2"/>
            </svg>
        ''',
        "book": f'''
            <svg width="{size}" height="{size}" viewBox="0 0 24 24"
                 fill="none" stroke="{color}" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round">
                <path d="M4 5.5A3.5 3.5 0 0 1 7.5 2H11v17H7.5A3.5 3.5 0 0 0 4 22V5.5Z"/>
                <path d="M20 5.5A3.5 3.5 0 0 0 16.5 2H13v17h3.5A3.5 3.5 0 0 1 20 22V5.5Z"/>
            </svg>
        ''',
        "calendar": f'''
            <svg width="{size}" height="{size}" viewBox="0 0 24 24"
                 fill="none" stroke="{color}" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round">
                <rect x="3" y="5" width="18" height="16" rx="2"/>
                <path d="M16 3v4M8 3v4M3 10h18"/>
            </svg>
        ''',
        "activity": f'''
            <svg width="{size}" height="{size}" viewBox="0 0 24 24"
                 fill="none" stroke="{color}" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round">
                <circle cx="13" cy="4" r="2"/>
                <path d="M7 21l3-7 3 2 2 5M6 11l4-4 4 3 3-2M10 7l-1 5"/>
            </svg>
        ''',
        "tag": f'''
            <svg width="{size}" height="{size}" viewBox="0 0 24 24"
                 fill="none" stroke="{color}" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round">
                <path d="M20 13 11 22l-9-9V4h9l9 9Z"/>
                <circle cx="7.5" cy="8.5" r="1.2"/>
            </svg>
        ''',
        "briefcase": f'''
            <svg width="{size}" height="{size}" viewBox="0 0 24 24"
                 fill="none" stroke="{color}" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round">
                <rect x="3" y="7" width="18" height="13" rx="2"/>
                <path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
                <path d="M3 12h18"/>
                <path d="M10 12v2h4v-2"/>
            </svg>
        ''',
        "document": f'''
            <svg width="{size}" height="{size}" viewBox="0 0 24 24"
                 fill="none" stroke="{color}" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round">
                <path d="M6 2h8l4 4v16H6z"/>
                <path d="M14 2v5h5M9 12h6M9 16h6"/>
            </svg>
        ''',
        "shoe": f'''
            <svg width="{size}" height="{size}" viewBox="0 0 24 24"
                 fill="none" stroke="{color}" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round">
                <path d="M4 15c3 0 5-3 6-7 2 3 4 5 8 6 2 .5 3 2 3 4H4z"/>
                <path d="M9 12l3 2M12 10l3 2"/>
            </svg>
        ''',
        "moon": f'''
            <svg width="{size}" height="{size}" viewBox="0 0 24 24"
                 fill="none" stroke="{color}" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round">
                <path d="M20.5 15.2A8.5 8.5 0 0 1 8.8 3.5 8.5 8.5 0 1 0 20.5 15.2Z"/>
            </svg>
        ''',
        "search": f'''
            <svg width="{size}" height="{size}" viewBox="0 0 24 24"
                 fill="none" stroke="{color}" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round">
                <circle cx="11" cy="11" r="7"/>
                <path d="m20 20-4-4"/>
            </svg>
        ''',
    }
    return icons.get(name, "")

# -----------------------------
# CLASSY NAVY + ORANGE + SILVER THEME
# -----------------------------
st.markdown("""
<style>
    :root{
        --navy:#13294B;
        --navy-2:#1E3A5F;
        --orange:#FF6A13;
        --silver:#E7EBF0;
        --silver-2:#F4F6F8;
        --white:#FFFFFF;
        --ink:#1F2937;
        --muted:#667085;
        --line:#D9DEE6;
    }

    .stApp{
        background:
            radial-gradient(circle at top right, rgba(255,106,19,.07), transparent 22%),
            linear-gradient(180deg,#FBFCFD 0%,#F3F5F8 100%);
    }

    .block-container{
        max-width:860px;
        padding-top:.75rem;
        padding-bottom:1.1rem;
    }

    #MainMenu, footer, header{visibility:hidden;}

    .app-header{
        height:78px;
        display:flex;
        align-items:center;
        justify-content:space-between;
        padding:0 2px 8px 2px;
        margin-bottom:6px;
        border-bottom:1px solid rgba(217,222,230,.9);
    }

    .brand-wrap{
        display:flex;
        align-items:center;
        gap:12px;
        min-width:0;
    }

    .ppl-brand{display:flex;align-items:center;gap:12px;margin:0;}
    .ppl-brand .mark{
        width:42px;height:42px;border-radius:13px;background:#FFFFFF;
        border:1px solid #D8DEE7;display:flex;align-items:center;justify-content:center;
        box-shadow:0 5px 14px rgba(19,41,75,.07);flex:0 0 42px;
    }

    .brand-copy{display:flex;flex-direction:column;justify-content:center;}
    .ppl-brand h1{
        font-size:27px;line-height:1;margin:0;color:var(--navy);
        font-family:Georgia,"Times New Roman",serif;font-weight:700;letter-spacing:-.02em;
    }
    .ppl-brand .accent{color:var(--orange);}
    .ppl-sub{
        font-size:10px;color:var(--muted);letter-spacing:.12em;text-transform:uppercase;
        margin:5px 0 0 1px;font-weight:750;white-space:nowrap;
    }
    .ppl-dots{display:flex;gap:6px;margin:0;flex:0 0 auto;}
    .ppl-dot{
        width:21px;height:21px;border-radius:50%;display:flex;align-items:center;justify-content:center;
        font-size:10px;border:1px solid var(--line);color:#667085;background:#fff;font-weight:700;
    }
    .ppl-dot.on{
        background:var(--navy);border-color:var(--navy);color:#fff;
        box-shadow:0 4px 10px rgba(19,41,75,.15);
    }

    .screen-content{
        width:100%;
        animation:softFade .18s ease-out;
    }

    @keyframes softFade{
        from{opacity:.82;}
        to{opacity:1;}
    }

    .intro-card{
        background:linear-gradient(135deg,#FFFFFF 0%,#F8FAFC 100%);
        border:1px solid var(--line);border-radius:16px;padding:10px 13px;margin-top:0;margin-bottom:9px;
        box-shadow:0 5px 16px rgba(19,41,75,.045);
    }
    .intro-title{
        color:var(--navy);font-family:Georgia,"Times New Roman",serif;
        font-size:18px;line-height:1.15;margin:0 0 2px 0;font-weight:700;
    }
    .intro-copy{color:var(--muted);font-size:12.5px;line-height:1.35;}

    .ppl-card{
        background:#FFFFFF;border:1px solid var(--line);border-radius:18px;
        padding:14px 14px 8px;margin-bottom:13px;box-shadow:0 5px 16px rgba(19,41,75,.045);
    }

    .ppl-tag{
        display:inline-flex;align-items:center;gap:8px;color:var(--navy);background:var(--silver-2);
        border:1px solid var(--line);border-radius:12px;padding:7px 10px;margin-bottom:9px;
        letter-spacing:.05em;text-transform:uppercase;font-size:10.5px;font-weight:800;
    }
    .ppl-tag svg{display:block;}
    .ppl-tag.warn{color:#B42318;background:#FFF4F2;border-color:#FDA29B;}

    .field-label{
        min-height:42px;display:flex;align-items:center;gap:9px;
        color:var(--navy);font-size:12px;font-weight:850;letter-spacing:.045em;
        text-transform:uppercase;white-space:nowrap;
    }
    .field-icon{
        width:34px;height:34px;border-radius:11px;display:flex;align-items:center;justify-content:center;
        background:linear-gradient(135deg,#F4F6F8,#E7EBF0);border:1px solid #D9DEE6;flex:0 0 34px;
    }

    .result-value-box{
        height:58px;
        width:100%;
        overflow-y:auto;
        overflow-x:hidden;
        box-sizing:border-box;
        background:#FBFCFD;
        border:1px solid #D9DEE6;
        border-radius:11px;
        color:#1F2937;
        padding:9px 14px;
        font-size:14px;
        line-height:1.4;
        display:flex;
        align-items:flex-start;
        scrollbar-width:thin;
        scrollbar-color:#B9C1CC transparent;
    }

    .result-value-box::-webkit-scrollbar{
        width:6px;
    }

    .result-value-box::-webkit-scrollbar-track{
        background:transparent;
    }

    .result-value-box::-webkit-scrollbar-thumb{
        background:#B9C1CC;
        border-radius:10px;
    }

    .result-items{
        margin:0;
        padding-left:18px;
        width:100%;
    }

    .result-items li{
        margin:0 0 3px 0;
    }

    .result-items li:last-child{
        margin-bottom:0;
    }

    .result-value-empty{
        color:#8A94A3;
        font-style:italic;
        width:100%;
        padding-top:1px;
    }

    .result-row-spacer{
        height:5px;
    }
    div[data-testid="stHorizontalBlock"]{gap:.75rem;}
    div[data-testid="stTextInput"]{margin-bottom:.1rem;}

    .stTextInput input,.stTextArea textarea{
        background:#FBFCFD !important;border:1px solid #D9DEE6 !important;
        border-radius:11px !important;color:#1F2937 !important;box-shadow:none !important;
        min-height:40px !important;
    }
    .stTextInput input:focus,.stTextArea textarea:focus{
        border-color:var(--orange) !important;box-shadow:0 0 0 1px rgba(255,106,19,.14) !important;
    }

    div.stButton > button{
        background:linear-gradient(180deg,#FF7A24 0%,#FF6A13 100%) !important;
        color:#fff !important;border:none !important;border-radius:15px !important;
        font-weight:800 !important;letter-spacing:.02em;padding:10px !important;
        box-shadow:0 7px 18px rgba(255,106,19,.22) !important;
    }
    div.stButton > button:hover{filter:brightness(1.03);transform:translateY(-1px);}

    .loading-accent{
        color:var(--orange);
    }

    .status-box{
        min-height:40px;
        width:100%;
        box-sizing:border-box;
        display:flex;
        align-items:center;
        justify-content:space-between;
        gap:12px;
        background:#FBFCFD;
        border:1px solid #D9DEE6;
        border-radius:11px;
        color:#667085;
        padding:9px 14px;
        font-size:13px;
        line-height:1.2;
    }

    .status-copy{
        color:#4B5565;
        font-weight:600;
    }

    .status-dot{
        width:9px;
        height:9px;
        border-radius:50%;
        background:var(--orange);
        flex:0 0 9px;
        box-shadow:0 0 0 4px rgba(255,106,19,.10);
        animation:pulseDot 1.25s ease-in-out infinite;
    }

    .status-dot.delay1{animation-delay:.18s;}
    .status-dot.delay2{animation-delay:.36s;}
    .status-dot.delay3{animation-delay:.54s;}

    @keyframes pulseDot{
        0%,100%{opacity:.35;transform:scale(.82);}
        50%{opacity:1;transform:scale(1);}
    }

    .results-hero{
        background:linear-gradient(135deg,#FFFFFF 0%,#F5F7FA 100%);
        border:1px solid var(--line);border-radius:18px;padding:14px 16px;margin-bottom:12px;
        box-shadow:0 8px 24px rgba(19,41,75,.06);
    }
    .results-kicker{
        color:var(--orange);font-size:10.5px;text-transform:uppercase;
        letter-spacing:.14em;font-weight:800;margin-bottom:7px;
    }
    .results-title{
        color:var(--navy);font-family:Georgia,"Times New Roman",serif;
        font-size:24px;line-height:1.15;font-weight:700;margin:0;
    }
    .results-copy{color:var(--muted);font-size:13.5px;margin-top:7px;}


    div[data-testid="stExpander"]{
        border:1px solid var(--line) !important;border-radius:14px !important;background:#fff !important;
    }
    .powered-by{
        text-align:center;
        margin-top:12px;
        padding-top:10px;
        border-top:1px solid rgba(217,222,230,.85);
        color:#7A8493;
        font-size:10.5px;
        letter-spacing:.05em;
    }
    .powered-by a{
        color:var(--navy);
        font-weight:800;
        text-decoration:none;
    }
    .powered-by .dot{
        display:inline-block;
        width:5px;height:5px;border-radius:50%;
        background:var(--orange);
        margin:0 6px 1px 6px;
    }


    @media (max-width:500px){
        .block-container{padding-left:1rem;padding-right:1rem;}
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

# -----------------------------
# HELPERS
# -----------------------------
def brand_header(subtitle):
    backpack = icon_svg("backpack", color="#FF6A13", size=25)
    st.markdown(f"""
    <div class="app-header">
        <div class="brand-wrap">
            <div class="ppl-brand">
                <div class="mark">{backpack}</div>
                <div class="brand-copy">
                    <h1>Pack<span class="accent">Pal</span></h1>
                    <div class="ppl-sub">{subtitle}</div>
                </div>
            </div>
        </div>
        <div class="ppl-dots">
            <div class="ppl-dot {'on' if st.session_state.screen == 1 else ''}">1</div>
            <div class="ppl-dot {'on' if st.session_state.screen == 2 else ''}">2</div>
            <div class="ppl-dot {'on' if st.session_state.screen == 3 else ''}">3</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def powered_by():
    st.markdown(
        """
        <div class="powered-by">
            POWERED BY <span class="dot"></span>
            <a href="https://azielon.com" target="_blank">AZIELON.COM</a>
        </div>
        """,
        unsafe_allow_html=True
    )


def input_card(title, icon_name, widget_func):
    icon = icon_svg(icon_name, color="#13294B", size=18)
    st.markdown(
        f'<div class="ppl-card"><span class="ppl-tag">{icon}{title}</span>',
        unsafe_allow_html=True
    )
    value = widget_func()
    st.markdown('</div>', unsafe_allow_html=True)
    return value


def compact_input_row(title, icon_name, placeholder, key):
    icon = icon_svg(icon_name, color="#13294B", size=17)
    label_col, input_col = st.columns([0.34, 0.66], gap="small")

    with label_col:
        st.markdown(
            f'<div class="field-label"><span class="field-icon">{icon}</span><span>{title}</span></div>',
            unsafe_allow_html=True
        )

    with input_col:
        value = st.text_input(
            title,
            placeholder=placeholder,
            key=key,
            label_visibility="collapsed"
        )

    return value


def result_row(title, icon_name, key, checklist):
    icon = icon_svg(icon_name, color="#13294B", size=17)
    items = checklist.get(key, [])

    # Escape model output before inserting it into HTML.
    safe_items = [html.escape(str(item)) for item in items]

    if safe_items:
        items_html = "".join(f"<li>{item}</li>" for item in safe_items)
        body_html = f'<ul class="result-items">{items_html}</ul>'
    else:
        body_html = '<div class="result-value-empty">Nothing to add.</div>'

    label_col, value_col = st.columns([0.34, 0.66], gap="small")

    with label_col:
        st.markdown(
            f'<div class="field-label"><span class="field-icon">{icon}</span><span>{title}</span></div>',
            unsafe_allow_html=True
        )

    with value_col:
        st.markdown(
            f'<div class="result-value-box">{body_html}</div>',
            unsafe_allow_html=True
        )

    st.markdown('<div class="result-row-spacer"></div>', unsafe_allow_html=True)



def loading_status_row(title, icon_name, message, dot_class=""):
    icon = icon_svg(icon_name, color="#13294B", size=17)
    label_col, value_col = st.columns([0.34, 0.66], gap="small")

    with label_col:
        st.markdown(
            f'<div class="field-label"><span class="field-icon">{icon}</span><span>{title}</span></div>',
            unsafe_allow_html=True
        )

    with value_col:
        status_html = (
            f'<div class="status-box">'
            f'<span class="status-copy">{message}</span>'
            f'<span class="status-dot {dot_class}"></span>'
            f'</div>'
        )
        st.markdown(status_html, unsafe_allow_html=True)


# =====================================================
# SCREEN 1 — INPUT
# =====================================================
if st.session_state.screen == 1:
    brand_header("Tell me about tomorrow")
    st.markdown("""
    <div class="intro-card">
        <div class="intro-title">Plan tonight. Stress less tomorrow.</div>
        <div class="intro-copy">Enter a few quick details. Use commas to separate multiple items.</div>
    </div>
    """, unsafe_allow_html=True)

    classes = compact_input_row(
        "Classes",
        "book",
        "Math, Biology, English...",
        "classes_input"
    )

    assignments = compact_input_row(
        "Due Tomorrow",
        "calendar",
        "Algebra worksheet, presentation, quiz...",
        "assignments_input"
    )

    activities = compact_input_row(
        "After School",
        "activity",
        "Soccer practice, club meeting...",
        "activities_input"
    )

    notes = compact_input_row(
        "Don't Forget",
        "tag",
        "Permission slip, charge laptop...",
        "notes_input"
    )

    if st.button("Build My Pack →", use_container_width=True):
        if not (classes or assignments or activities or notes):
            st.warning("Please enter some school information.")
        else:
            st.session_state.classes = classes
            st.session_state.assignments = assignments
            st.session_state.activities = activities
            st.session_state.notes = notes
            st.session_state.screen = 2
            st.rerun()

    powered_by()

# =====================================================
# SCREEN 2 — LOADING
# =====================================================
elif st.session_state.screen == 2:
    brand_header("Building your plan")

    # Same content structure as Screens 1 and 3.
    st.markdown("""
    <div class="intro-card">
        <div class="intro-title">
            Packing <span class="loading-accent">tomorrow...</span>
        </div>
        <div class="intro-copy">
            PackPal is organizing your classes, assignments, activities, and reminders.
        </div>
    </div>
    """, unsafe_allow_html=True)

    loading_status_row("Classes", "book", "Checking classes")
    loading_status_row("Due Tomorrow", "calendar", "Reviewing assignments", "delay1")
    loading_status_row("After School", "activity", "Adding activity gear", "delay2")
    loading_status_row("Don't Forget", "tag", "Finalizing your plan", "delay3")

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

    result = None
    cleaned_result = ""

    checklist_schema = {
        "type": "object",
        "properties": {
            "must_pack": {"type": "array", "items": {"type": "string"}},
            "to_complete": {"type": "array", "items": {"type": "string"}},
            "activity_items": {"type": "array", "items": {"type": "string"}},
            "prepare_tonight": {"type": "array", "items": {"type": "string"}},
            "items_to_confirm": {"type": "array", "items": {"type": "string"}}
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
            options={"temperature": 0}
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

    powered_by()
    st.rerun()

# =====================================================
# SCREEN 3 — RESULTS
# =====================================================
elif st.session_state.screen == 3:
    brand_header("Tomorrow, packed")
    if st.session_state.error:
        st.markdown(
            f'''
            <div class="ppl-card">
                <span class="ppl-tag warn">Problem</span>
                <p>{st.session_state.error}</p>
            </div>
            ''',
            unsafe_allow_html=True
        )

        if "raw_result" in st.session_state:
            with st.expander("Raw AI response"):
                st.code(st.session_state.raw_result)

    else:
        checklist = st.session_state.checklist

        st.markdown("""
        <div class="intro-card">
            <div class="intro-title">You’re ready for tomorrow.</div>
            <div class="intro-copy">Your plan is organized below. Scroll inside a result box only when it contains more items.</div>
        </div>
        """, unsafe_allow_html=True)

        result_row("Pack", "briefcase", "must_pack", checklist)
        result_row("Finish", "document", "to_complete", checklist)
        result_row("Activity", "shoe", "activity_items", checklist)
        result_row("Tonight", "moon", "prepare_tonight", checklist)
        result_row("Double-Check", "search", "items_to_confirm", checklist)

        with st.expander("View raw JSON"):
            st.json(checklist)

    if st.button("Start Over", use_container_width=True):
        st.session_state.screen = 1
        st.session_state.checklist = None
        st.session_state.error = None
        st.rerun()

    powered_by()
