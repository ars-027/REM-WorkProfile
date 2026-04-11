import streamlit as st
import os
import json
from pathlib import Path
from streamlit_pdf_viewer import pdf_viewer  # Make sure to install this!

# ─────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Ayush | Portfolio & Assignments",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CSS — premium dark-mode glassmorphism theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #1a1a2e 40%, #16213e 100%);
}

section[data-testid="stSidebar"] {
    background: rgba(15, 12, 41, 0.85);
    backdrop-filter: blur(16px);
    border-right: 1px solid rgba(255,255,255,0.06);
}

.glass-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 28px 32px;
    margin-bottom: 24px;
    backdrop-filter: blur(12px);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.glass-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(99, 102, 241, 0.15);
}

.hero { text-align: center; padding: 48px 16px 36px; }
.hero h1 {
    font-size: 3.2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #818cf8 0%, #c084fc 50%, #f472b6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 8px;
}

.section-heading {
    font-size: 1.6rem;
    font-weight: 700;
    color: #c4b5fd;
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 10px;
}

.stat-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(99,102,241,0.12);
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 999px;
    padding: 8px 20px;
    color: #a5b4fc;
    font-size: 0.92rem;
    margin: 4px;
}

.skill-badge {
    display: inline-block;
    background: linear-gradient(135deg, rgba(129,140,248,0.15), rgba(192,132,252,0.15));
    border: 1px solid rgba(129,140,248,0.3);
    border-radius: 10px;
    padding: 8px 18px;
    color: #c4b5fd;
    font-size: 0.88rem;
    margin: 4px;
}

.pdf-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 14px;
}

.contact-link {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    color: #a5b4fc;
    text-decoration: none;
    padding: 10px 20px;
    border-radius: 12px;
    background: rgba(99,102,241,0.08);
    border: 1px solid rgba(99,102,241,0.2);
    margin: 4px;
}

.custom-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(129,140,248,0.3), transparent);
    margin: 32px 0;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Data helpers
# ─────────────────────────────────────────────
# Changed to point to the GitHub 'assignments' folder
ASSIGNMENTS_DIR = Path("assignments")
ASSIGNMENTS_DIR.mkdir(exist_ok=True)
META_FILE = ASSIGNMENTS_DIR / "meta.json"

def load_meta():
    if META_FILE.exists():
        try:
            return json.loads(META_FILE.read_text())
        except json.JSONDecodeError:
            return []
    return []

def save_meta(data):
    META_FILE.write_text(json.dumps(data, indent=2))

def get_all_assignments():
    """Scans the GitHub folder so files show up even without meta.json updates."""
    meta = load_meta()
    meta_dict = {m["filename"]: m for m in meta}
    
    current_assignments = []
    for pdf_path in ASSIGNMENTS_DIR.glob("*.pdf"):
        fname = pdf_path.name
        if fname in meta_dict:
            current_assignments.append(meta_dict[fname])
        else:
            current_assignments.append({
                "filename": fname,
                "subject": "GitHub Upload",
                "description": "Added directly via repository",
                "size_kb": round(pdf_path.stat().st_size / 1024, 1)
            })
    return current_assignments

def save_uploaded_pdf(uploaded_file, subject, description):
    file_path = ASSIGNMENTS_DIR / uploaded_file.name
    file_path.write_bytes(uploaded_file.getbuffer())
    meta = load_meta()
    meta = [m for m in meta if m["filename"] != uploaded_file.name] # prevent duplicates
    meta.append({
        "filename": uploaded_file.name,
        "subject": subject,
        "description": description,
        "size_kb": round(len(uploaded_file.getbuffer()) / 1024, 1),
    })
    save_meta(meta)

def delete_pdf(filename):
    meta = [m for m in load_meta() if m["filename"] != filename]
    save_meta(meta)
    fpath = ASSIGNMENTS_DIR / filename
    if fpath.exists(): fpath.unlink()

# ─────────────────────────────────────────────
# Profile Data
# ─────────────────────────────────────────────
PROFILE = {
    "name": "Ayush Shirodkar",
    "tagline": "AI/ML Engineering Student • Full-Stack Developer",
    "about": (
        "I am a final-year engineering student with a focus on AI and Machine Learning. "
        "I specialize in building intelligent systems like Medi-Vision Hybrid and prescription automation tools."
    ),
    "skills": ["Python", "Streamlit", "Flask", "React", "Machine Learning", "Deep Learning", "SQL", "Git"],
    "education": [
        {
            "degree": "B.Tech (Honors in AI & ML)",
            "institution": "Engineering University",
            "period": "2022 – 2026",
            "details": "Specializing in medical imaging diagnostics and process automation.",
        }
    ],
    "projects": [
        {
            "title": "Medi-Vision Hybrid",
            "tech": "Python • DL • Web",
            "description": "Diagnostic platform for medical imaging using hybrid deep learning models.",
        },
        {
            "title": "IP-Guard System",
            "tech": "Flask • Custom NER",
            "description": "Intellectual property risk assessment system with reduced false-positive rates.",
        },
    ],
    "contact": {
        "email": "shirodkarayush10@gmail.com",
        "github": "https://github.com/ars-027",
        "linkedin": "https://www.linkedin.com/in/ayushshirodkar/",
    },
}

# ─────────────────────────────────────────────
# Sidebar Navigation
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧭 Navigation")
    page = st.radio("Go to", ["🏠 Home", "📄 Assignments", "📬 Contact"], label_visibility="collapsed")
    st.markdown("---")
    st.markdown(f"<div style='text-align:center;'><span style='color:#818cf8; font-weight:700;'>{PROFILE['name']}</span></div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Page Content
# ─────────────────────────────────────────────
if page == "🏠 Home":
    st.markdown(f"<div class='hero'><h1>{PROFILE['name']}</h1><p style='color:#a5b4fc;'>{PROFILE['tagline']}</p></div>", unsafe_allow_html=True)
    
    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<div class="stat-pill">🛠️ {len(PROFILE["skills"])} Skills</div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="stat-pill">🎓 Graduating 2026</div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="stat-pill">📄 {len(get_all_assignments())} Assignments</div>', unsafe_allow_html=True)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">👋 About Me</div>', unsafe_allow_html=True)
    st.markdown(f"<div class='section-sub'>{PROFILE['about']}</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-heading">🛠️ Tech Stack</div>', unsafe_allow_html=True)
    skills_html = "".join([f'<span class="skill-badge">{s}</span>' for s in PROFILE["skills"]])
    st.markdown(f"<div>{skills_html}</div>", unsafe_allow_html=True)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">🚀 Key Projects</div>', unsafe_allow_html=True)
    proj_cols = st.columns(2)
    for i, proj in enumerate(PROFILE["projects"]):
        with proj_cols[i % 2]:
            st.markdown(f"<div class='glass-card'><h4>{proj['title']}</h4><small style='color:#818cf8;'>{proj['tech']}</small><p style='font-size:0.9rem;'>{proj['description']}</p></div>", unsafe_allow_html=True)

elif page == "📄 Assignments":
    st.markdown('<div class="section-heading">📄 My Assignments</div>', unsafe_allow_html=True)
    
    # Kept the expander for local testing, but remember Cloud uploads via this UI are temporary!
    with st.expander("➕ Upload New Assignment (Temporary Session Use)"):
        with st.form("upload_form", clear_on_submit=True):
            uploaded = st.file_uploader("Select PDF", type=["pdf"])
            subject = st.text_input("Subject")
            desc = st.text_input("Short Description")
            if st.form_submit_button("Upload") and uploaded:
                save_uploaded_pdf(uploaded, subject, desc)
                st.success("File saved!")
                st.rerun()

    assignments_list = get_all_assignments()
    
    if not assignments_list:
        st.info("No assignments yet. Commit PDF files to your 'assignments' folder on GitHub to see them here!")
    else:
        for entry in assignments_list:
            col1, col2, col3 = st.columns([0.7, 0.15, 0.15])
            with col1:
                st.markdown(f"<div class='pdf-card'><b>{entry['filename']}</b><br><small>{entry['subject']} | {entry['size_kb']}KB</small></div>", unsafe_allow_html=True)
            with col2:
                if st.button("👁️ View", key=f"view_{entry['filename']}"):
                    st.session_state["viewing_pdf"] = entry["filename"]
            with col3:
                if st.button("🗑️ Delete", key=f"del_{entry['filename']}"):
                    delete_pdf(entry["filename"])
                    st.rerun()

    if "viewing_pdf" in st.session_state:
        viewing = st.session_state["viewing_pdf"]
        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
        
        pdf_path = ASSIGNMENTS_DIR / viewing
        
        if pdf_path.exists():
            # Header and Close Button
            title_col, btn_col = st.columns([0.85, 0.15])
            with title_col:
                st.markdown(f"<h3 style='color:#c4b5fd;'>📖 Viewing: {viewing}</h3>", unsafe_allow_html=True)
            with btn_col:
                if st.button("✖️ Close", use_container_width=True):
                    del st.session_state["viewing_pdf"]
                    st.rerun()
            
            # Read PDF binary data
            with open(pdf_path, "rb") as pdf_file:
                pdf_bytes = pdf_file.read()
            
            # 1. Native Download Button (Always Works)
            st.download_button(
                label="⬇️ Download PDF",
                data=pdf_bytes,
                file_name=viewing,
                mime="application/pdf",
                type="primary"
            )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # 2. Use the dedicated Streamlit component instead of HTML tags
            try:
                pdf_viewer(input=pdf_bytes, width=800, height=800)
            except Exception as e:
                st.error("Viewer component failed. Please use the download button above.")
                
        else:
            st.error("File not found on disk.")

elif page == "📬 Contact":
    st.markdown('<div class="section-heading">📬 Contact</div>', unsafe_allow_html=True)
    st.markdown(f"""
        <div class="glass-card" style="max-width:500px;">
            <a href="mailto:{PROFILE['contact']['email']}" class="contact-link">✉️ {PROFILE['contact']['email']}</a><br>
            <a href="{PROFILE['contact']['github']}" class="contact-link">🐙 GitHub</a><br>
            <a href="{PROFILE['contact']['linkedin']}" class="contact-link">🔗 LinkedIn</a>
        </div>
    """, unsafe_allow_html=True)
