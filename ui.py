import streamlit as st

import crypto
import database as db


_AVATAR_PALETTE = ["#5b7ea6", "#6f9c76", "#8a6a9c", "#c9a34e", "#a97b76", "#4f9a94"]

_NAV_PAGES = ["Meus registros", "Novo registro", "Configurações"]

COMMON_SERVICES = [
    "Gmail",
    "Outlook / Hotmail",
    "Yahoo Mail",
    "Facebook",
    "Instagram",
    "WhatsApp",
    "YouTube",
    "Netflix",
    "Spotify",
    "Amazon",
    "GitHub",
    "LinkedIn",
    "Twitter / X",
    "iCloud / Apple ID",
    "Banco / Internet Banking",
    "Outros",
]


def _avatar_color(name: str) -> str:
    if not name:
        return _AVATAR_PALETTE[0]
    return _AVATAR_PALETTE[sum(ord(c) for c in name) % len(_AVATAR_PALETTE)]


def _avatar_html(name: str, size: int = 40) -> str:
    letter = (name.strip()[:1] or "?").upper()
    color = _avatar_color(name)
    return (
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;'
        f'background:{color};color:#ffffff;display:flex;align-items:center;'
        f'justify-content:center;font-family:var(--font-body);font-weight:600;'
        f'font-size:{size*0.42}px;flex-shrink:0;">{letter}</div>'
    )


def _dial_icon(size: int = 56) -> str:
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 64 64" fill="none"
         xmlns="http://www.w3.org/2000/svg">
        <circle cx="32" cy="32" r="27" stroke="var(--accent)" stroke-width="2.5"/>
        <line x1="32" y1="7" x2="32" y2="15" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round"/>
        <line x1="32" y1="49" x2="32" y2="57" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round"/>
        <line x1="7" y1="32" x2="15" y2="32" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round"/>
        <line x1="49" y1="32" x2="57" y2="32" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round"/>
        <line x1="32" y1="32" x2="32" y2="14" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round"/>
        <circle cx="32" cy="32" r="4.5" fill="var(--accent)"/>
    </svg>
    """


def inject_css():
    theme = st.session_state.get("theme", "dark")

    if theme == "dark":
        bg, panel, panel_alt, border = "#0d1117", "#141b26", "#1b2430", "#2a3441"
        text, subtext = "#e9edf2", "#8d97a5"
        accent, accent_hover, accent_text = "#c9a34e", "#dab863", "#1a1406"
        success, danger = "#5fb28a", "#d9695f"
    else:
        bg, panel, panel_alt, border = "#f2f4f7", "#ffffff", "#e9edf2", "#d7dce3"
        text, subtext = "#1a2029", "#5c6675"
        accent, accent_hover, accent_text = "#a9822f", "#8f6e26", "#ffffff"
        success, danger = "#2f8f66", "#c14a3f"

    st.markdown(f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&display=swap');

        :root {{
            --bg: {bg}; --panel: {panel}; --panel-alt: {panel_alt}; --border: {border};
            --text: {text}; --subtext: {subtext};
            --accent: {accent}; --accent-hover: {accent_hover}; --accent-text: {accent_text};
            --success: {success}; --danger: {danger};
            --font-display: 'Fraunces', Georgia, serif;
            --font-body: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }}

        html, body, [class*="css"] {{ font-family: var(--font-body); }}
        .stApp {{ background-color: var(--bg); }}
        [data-testid="stHeader"] {{ background-color: var(--bg); }}
        [data-testid="stAppViewContainer"] {{ color: var(--text); }}
        .block-container {{ padding-top: 2.5rem; }}

        h1, h2, h3 {{
            font-family: var(--font-display) !important;
            font-weight: 600 !important;
            letter-spacing: -0.01em;
            color: var(--text) !important;
        }}
        p, span, label, li, .stMarkdown {{ color: var(--text); }}
        .subtext {{ color: var(--subtext); }}

        /* ---------- Widgets nativos (funcionam nos dois temas) ---------- */
        .stTextInput input, .stTextInput textarea, [data-baseweb="input"] {{
            background-color: var(--panel-alt) !important;
            color: var(--text) !important;
            border: 1px solid var(--border) !important;
            border-radius: 8px !important;
        }}
        .stTextInput input::placeholder {{ color: var(--subtext) !important; opacity: 1; }}
        .stTextInput label, .stForm label {{ color: var(--subtext) !important; font-size: 0.85rem; }}
        [data-testid="stForm"] {{
            border: 1px solid var(--border) !important;
            border-radius: 12px !important;
            background-color: var(--panel) !important;
            padding: 1.4rem 1.4rem 0.6rem 1.4rem !important;
        }}
        [data-testid="stCodeBlock"] pre {{
            background-color: var(--panel-alt) !important;
            border: 1px solid var(--border) !important;
            color: var(--text) !important;
        }}
        [data-testid="stCaptionContainer"] {{ color: var(--subtext) !important; }}

        /* ---------- Sidebar ---------- */
        [data-testid="stSidebar"] {{
            background-color: var(--panel-alt);
            border-right: 1px solid var(--border);
        }}
        .brand-row {{ display: flex; align-items: center; gap: 0.7rem; margin-bottom: 0.15rem; }}
        .brand-name {{ font-family: var(--font-display); font-size: 1.25rem;
                        font-weight: 600; line-height: 1.1; color: var(--text); }}
        .brand-tagline {{ color: var(--subtext); font-size: 0.8rem; margin: 0 0 1.2rem 3.3rem; }}
        .sidebar-footnote {{ color: var(--subtext); font-size: 0.76rem; line-height: 1.5; padding-top: 0.6rem; }}

        /* ---------- Navegação (botões, sem o radio nativo) ---------- */
        div[class*="st-key-nav_"] .stButton > button[kind="secondary"] {{
            text-align: left; justify-content: flex-start;
            background-color: transparent !important; border: 1px solid transparent !important;
        }}
        div[class*="st-key-nav_"] .stButton > button[kind="secondary"]:hover {{
            background-color: var(--panel) !important; border-color: var(--border) !important;
        }}
        div[class*="st-key-nav_"] .stButton > button[kind="primary"] {{
            text-align: left; justify-content: flex-start;
        }}

        /* ---------- Cabeçalho de página ---------- */
        .page-title {{ font-family: var(--font-display); font-size: 1.7rem;
                        font-weight: 600; margin-bottom: 0.1rem; }}
        .page-subtitle {{ color: var(--subtext); font-size: 0.92rem; margin-bottom: 1.4rem; }}

        /* ---------- Chips de métricas ---------- */
        .metric-row {{ display: flex; gap: 0.9rem; margin-bottom: 1.5rem; flex-wrap: wrap; }}
        .metric-chip {{ background: var(--panel); border: 1px solid var(--border);
                         border-radius: 10px; padding: 0.7rem 1.1rem; min-width: 140px; }}
        .metric-chip .value {{ font-family: var(--font-display); font-size: 1.4rem;
                                font-weight: 600; color: var(--text); }}
        .metric-chip .label {{ color: var(--subtext); font-size: 0.78rem; margin-top: 0.1rem; }}

        /* ---------- Cartões do cofre (contêiner real com key="card_<id>") ---------- */
        div[class*="st-key-card_"] {{
            background-color: var(--panel);
            border: 1px solid var(--border);
            border-left: 3px solid var(--accent);
            border-radius: 10px;
            padding: 1rem 1.3rem 0.4rem 1.3rem;
            margin-bottom: 0.9rem;
        }}
        .vault-head {{ display: flex; align-items: center; gap: 0.8rem; margin-bottom: 0.5rem; }}
        .vault-service {{ font-size: 1.02rem; font-weight: 600; color: var(--text); line-height: 1.2; }}
        .vault-username {{ font-size: 0.85rem; color: var(--subtext); }}
        .vault-secret {{
            font-family: 'SFMono-Regular', Consolas, monospace;
            color: var(--subtext); font-size: 0.95rem; letter-spacing: 0.14em;
            padding: 0.3rem 0;
        }}
        /* cartão estático (sem widgets) usado só na tela de Configurações */
        .spec-card {{
            background-color: var(--panel); border: 1px solid var(--border);
            border-radius: 10px; padding: 0.3rem 1.3rem;
        }}

        /* ---------- Botões ---------- */
        .stButton > button, button[kind="secondary"] {{
            border-radius: 8px !important;
            border: 1px solid var(--border) !important;
            background-color: var(--panel) !important;
            color: var(--text) !important;
            padding: 0.42rem 1rem !important;
            font-weight: 500 !important;
            font-size: 0.9rem !important;
            transition: border-color 0.12s ease, color 0.12s ease !important;
            width: 100%;
        }}
        .stButton > button:hover, button[kind="secondary"]:hover {{
            border-color: var(--accent) !important; color: var(--accent-hover) !important;
        }}
        .stButton > button p {{ color: inherit !important; }}
        button[kind="primary"] {{
            background-color: var(--accent) !important;
            border: 1px solid var(--accent) !important;
            color: var(--accent-text) !important;
            font-weight: 600 !important;
        }}
        button[kind="primary"]:hover {{ background-color: var(--accent-hover) !important;
                                          border-color: var(--accent-hover) !important; }}
        button[kind="primary"] p {{ color: inherit !important; }}
        div[class*="st-key-del_"] button {{ color: var(--danger) !important; }}
        div[class*="st-key-del_"] button:hover {{ border-color: var(--danger) !important; }}

        /* ---------- Selectbox nativo (lista de serviços) ---------- */
        [data-baseweb="select"] > div {{
            background-color: var(--panel-alt) !important;
            border-color: var(--border) !important;
            color: var(--text) !important;
            border-radius: 8px !important;
        }}
        [data-baseweb="select"] * {{ color: var(--text) !important; }}
        [data-baseweb="popover"] [role="listbox"] {{
            background-color: var(--panel) !important;
            border: 1px solid var(--border) !important;
        }}
        [role="option"] {{ background-color: var(--panel) !important; color: var(--text) !important; }}
        [role="option"]:hover, [aria-selected="true"][role="option"] {{
            background-color: var(--panel-alt) !important;
        }}
        .stSelectbox label {{ color: var(--subtext) !important; font-size: 0.85rem; }}

        /* ---------- Tela de autenticação (contêiner real com key="auth_card") ---------- */
        div[class*="st-key-auth_card"] {{
            max-width: 400px; margin: 6vh auto 0 auto;
            background-color: var(--panel);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 2.2rem 2.2rem 1.6rem 2.2rem;
            text-align: center;
        }}
        .auth-icon {{ margin-bottom: 0.7rem; }}
        .auth-title {{ font-family: var(--font-display); font-size: 1.55rem;
                        font-weight: 600; margin-bottom: 0.3rem; }}
        .auth-subtitle {{ color: var(--subtext); font-size: 0.9rem; margin-bottom: 1.4rem; }}

        /* ---------- Spec sheet (Configurações) ---------- */
        .spec-row {{ display: flex; justify-content: space-between; align-items: baseline;
                     padding: 0.65rem 0; border-bottom: 1px solid var(--border); }}
        .spec-row:last-child {{ border-bottom: none; }}
        .spec-label {{ color: var(--subtext); font-size: 0.88rem; }}
        .spec-value {{ color: var(--text); font-size: 0.9rem; font-weight: 500; text-align: right; }}

        /* ---------- Estado vazio ---------- */
        .empty-state {{ border: 1px dashed var(--border); border-radius: 12px;
                         padding: 2.4rem 1.5rem; text-align: center; color: var(--subtext); }}

        hr {{ border-color: var(--border); }}

        @media (max-width: 900px) {{
            div[class*="st-key-auth_card"] {{ margin: 3vh 1rem 0 1rem; max-width: none; }}
        }}
    </style>
    """, unsafe_allow_html=True)


def render_theme_toggle(key_suffix: str = "default"):
    theme = st.session_state.get("theme", "dark")
    label = "Tema claro" if theme == "dark" else "Tema escuro"
    if st.button(label, key=f"theme_toggle_{key_suffix}", use_container_width=True):
        st.session_state["theme"] = "light" if theme == "dark" else "dark"
        st.rerun()


def render_setup():
    with st.container(key="auth_card"):
        st.markdown(f'<div class="auth-icon">{_dial_icon(52)}</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-title">Crie seu cofre</div>', unsafe_allow_html=True)

        pwd1 = st.text_input("Nova master password", type="password", key="setup_pwd1")
        pwd2 = st.text_input("Confirme a master password", type="password", key="setup_pwd2")

        if st.button("Criar cofre", type="primary", use_container_width=True):
            if len(pwd1) < 12:
                st.error("A master password deve ter pelo menos 12 caracteres.")
            elif pwd1 != pwd2:
                st.error("As senhas digitadas não coincidem.")
            else:
                salt = crypto.generate_salt()
                key = crypto.derive_key(pwd1, salt)
                nonce, ciphertext = crypto.encrypt("VAULT_OK", key)
                db.save_master_config(salt, nonce, ciphertext)
                st.success("Cofre criado. Faça login para continuar.")
                st.rerun()


def render_login():
    with st.container(key="auth_card"):
        st.markdown(f'<div class="auth-icon">{_dial_icon(52)}</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-title">Cofre de senhas</div>', unsafe_allow_html=True)

        locked, remaining = db.is_locked()
        if locked:
            st.warning(
                f"Muitas tentativas incorretas. Tente novamente em {int(remaining) + 1} segundos."
            )
        else:
            pwd = st.text_input("Master password", type="password", key="login_pwd",
                                 label_visibility="collapsed", placeholder="Master password")
            if st.button("Desbloquear", type="primary", use_container_width=True):
                cfg = db.get_master_config()
                key = crypto.derive_key(pwd, cfg["salt"])
                try:
                    result = crypto.decrypt(cfg["verifier_nonce"], cfg["verifier_ciphertext"], key)
                    if result != "VAULT_OK":
                        raise ValueError("verificador inválido")
                    db.reset_failed_attempts()
                    st.session_state["vault_key"] = key
                    st.session_state["authenticated"] = True
                    st.rerun()
                except Exception:
                    _, lock_until = db.register_failed_attempt()
                    if lock_until:
                        st.error(
                            "Master password incorreta. Bloqueio temporário ativado "
                            "devido a múltiplas tentativas."
                        )
                    else:
                        st.error("Master password incorreta.")


def render_app():
    key = st.session_state["vault_key"]

    if "page" not in st.session_state:
        st.session_state["page"] = _NAV_PAGES[0]

    with st.sidebar:
        st.markdown(
            f'<div class="brand-row">{_dial_icon(30)}'
            f'<span class="brand-name">Cofre</span></div>',
            unsafe_allow_html=True,
        )

        for label in _NAV_PAGES:
            active = st.session_state["page"] == label
            with st.container(key=f"nav_{label.replace(' ', '_')}"):
                if st.button(label, key=f"nav_btn_{label}",
                              type="primary" if active else "secondary",
                              use_container_width=True):
                    st.session_state["page"] = label
                    st.rerun()

        st.divider()
        render_theme_toggle("sidebar")
        if st.button("Sair e bloquear", use_container_width=True):
            for k in ("vault_key", "authenticated", "reveal_ids", "editing_id",
                      "confirm_delete_id", "page"):
                st.session_state.pop(k, None)
            st.rerun()

    page = st.session_state["page"]
    if page == "Meus registros":
        render_vault_list(key)
    elif page == "Novo registro":
        render_new_entry(key)
    else:
        render_settings()


def render_vault_list(key: bytes):
    entries = db.get_all_entries()

    st.markdown('<div class="page-title">Meus registros</div>', unsafe_allow_html=True)

    if not entries:
        st.markdown(
            f'<div class="empty-state">{_dial_icon(40)}'
            '<p style="margin-top:0.8rem;">Seu cofre está vazio.<br>'
            'Adicione o primeiro registro em "Novo registro", no menu lateral.</p></div>',
            unsafe_allow_html=True,
        )
        return

    last_updated = max(e["updated_at"] for e in entries)[:10]
    st.markdown(f"""
    <div class="metric-row">
        <div class="metric-chip"><div class="value">{len(entries)}</div>
            <div class="label">Registros salvos</div></div>
        <div class="metric-chip"><div class="value">{last_updated}</div>
            <div class="label">Última atualização</div></div>
    </div>
    """, unsafe_allow_html=True)

    if "reveal_ids" not in st.session_state:
        st.session_state["reveal_ids"] = set()

    search = st.text_input("Buscar por serviço", "", placeholder="Buscar por serviço…",
                            label_visibility="collapsed")
    if search:
        entries = [e for e in entries if search.lower() in e["service"].lower()]

    for entry in entries:
        eid = entry["id"]
        color = _avatar_color(entry["service"])
        st.markdown(
            f'<style>div[class*="st-key-card_{eid}"] {{ border-left-color: {color} !important; }}</style>',
            unsafe_allow_html=True,
        )
        with st.container(key=f"card_{eid}"):
            col1, col2 = st.columns([3, 2])

            with col1:
                st.markdown(
                    f'<div class="vault-head">{_avatar_html(entry["service"])}'
                    f'<div><div class="vault-service">{entry["service"]}</div>'
                    f'<div class="vault-username">{entry["username"]}</div></div></div>',
                    unsafe_allow_html=True,
                )
                if eid in st.session_state["reveal_ids"]:
                    try:
                        plain = crypto.decrypt(entry["password_nonce"], entry["password_ciphertext"], key)
                        st.code(plain, language=None)
                    except Exception:
                        st.error("Não foi possível decriptar este registro.")
                else:
                    st.markdown('<div class="vault-secret">••••••••••••</div>', unsafe_allow_html=True)

            with col2:
                b1, b2, b3 = st.columns(3)
                with b1:
                    revealing = eid in st.session_state["reveal_ids"]
                    if st.button("Ocultar" if revealing else "Revelar", key=f"reveal_{eid}",
                                  help="Ocultar senha" if revealing else "Revelar senha"):
                        if revealing:
                            st.session_state["reveal_ids"].remove(eid)
                        else:
                            st.session_state["reveal_ids"].add(eid)
                        st.rerun()
                with b2:
                    if st.button("Editar", key=f"edit_{eid}", help="Editar registro"):
                        st.session_state["editing_id"] = eid
                        st.rerun()
                with b3:
                    with st.container(key=f"del_{eid}"):
                        if st.button("Excluir", key=f"delbtn_{eid}", help="Excluir registro"):
                            st.session_state["confirm_delete_id"] = eid
                            st.rerun()

    if st.session_state.get("confirm_delete_id"):
        eid = st.session_state["confirm_delete_id"]
        entry = db.get_entry(eid)
        if entry:
            st.warning(f"Excluir o registro **{entry['service']}**? Essa ação não pode ser desfeita.")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Confirmar exclusão", type="primary", key="confirm_del_yes"):
                    db.delete_entry(eid)
                    st.session_state.pop("confirm_delete_id", None)
                    st.success("Registro excluído.")
                    st.rerun()
            with c2:
                if st.button("Cancelar", key="confirm_del_no"):
                    st.session_state.pop("confirm_delete_id", None)
                    st.rerun()

    if st.session_state.get("editing_id"):
        render_edit_form(st.session_state["editing_id"], key)


def render_edit_form(entry_id: int, key: bytes):
    entry = db.get_entry(entry_id)
    if not entry:
        st.session_state.pop("editing_id", None)
        return

    st.divider()
    st.markdown(f'<div class="page-title" style="font-size:1.3rem;">Editar {entry["service"]}</div>',
                unsafe_allow_html=True)

    current_service = entry["service"]
    known_services = COMMON_SERVICES[:-1]
    default_index = (
        known_services.index(current_service)
        if current_service in known_services
        else len(COMMON_SERVICES) - 1
    )
    service_choice = st.selectbox(
        "Serviço", COMMON_SERVICES, index=default_index, key=f"edit_service_choice_{entry_id}"
    )
    if service_choice == "Outros":
        prefill = current_service if current_service not in known_services else ""
        custom_service = st.text_input(
            "Nome do serviço", value=prefill, key=f"edit_service_custom_{entry_id}"
        )
    else:
        custom_service = ""

    with st.form(key=f"edit_form_{entry_id}"):
        new_username = st.text_input("Usuário", value=entry["username"])
        new_password = st.text_input("Nova senha (deixe em branco para manter a atual)", type="password")

        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("Salvar alterações", type="primary", use_container_width=True)
        with col2:
            cancelled = st.form_submit_button("Cancelar", use_container_width=True)

        if submitted:
            new_service = custom_service.strip() if service_choice == "Outros" else service_choice
            if not new_service:
                st.error("Informe o nome do serviço.")
            else:
                if new_password:
                    nonce, ciphertext = crypto.encrypt(new_password, key)
                    db.update_entry(entry_id, new_service, new_username, nonce, ciphertext)
                else:
                    db.update_entry(entry_id, new_service, new_username)
                st.session_state.pop("editing_id", None)
                st.success("Registro atualizado.")
                st.rerun()

        if cancelled:
            st.session_state.pop("editing_id", None)
            st.rerun()


def render_new_entry(key: bytes):
    st.markdown('<div class="page-title">Novo registro</div>', unsafe_allow_html=True)

    service_choice = st.selectbox("Serviço", COMMON_SERVICES, key="new_service_choice")
    custom_service = ""
    if service_choice == "Outros":
        custom_service = st.text_input(
            "Nome do serviço", key="new_service_custom", placeholder="Digite o nome do serviço"
        )

    with st.form("new_entry_form", clear_on_submit=True):
        username = st.text_input("Usuário ou e-mail")
        password = st.text_input("Senha", type="password")
        submitted = st.form_submit_button("Criar registro", type="primary", use_container_width=True)

        if submitted:
            service = custom_service.strip() if service_choice == "Outros" else service_choice
            if not service or not username or not password:
                st.error("Preencha todos os campos.")
            else:
                nonce, ciphertext = crypto.encrypt(password, key)
                db.add_entry(service, username, nonce, ciphertext)
                st.session_state.pop("new_service_custom", None)
                st.success(f'Registro para "{service}" criado.')
                st.rerun()


def _spec_row(label: str, value: str) -> str:
    return f'<div class="spec-row"><span class="spec-label">{label}</span><span class="spec-value">{value}</span></div>'


def render_settings():
    st.markdown('<div class="page-title">Configurações</div>', unsafe_allow_html=True)

    rows = [
        ("Criptografia dos registros", "AES-256-GCM (autenticada)"),
        ("Derivação da chave mestra", "Argon2id, 64 MB de memória, 3 iterações"),
        ("Armazenamento", "MySQL (XAMPP)"),
        ("Master password", "Nunca gravada em disco"),
        ("Proteção contra força bruta", "Bloqueio progressivo por tentativa"),
    ]
    st.markdown(
        '<div class="spec-card">' + "".join(_spec_row(l, v) for l, v in rows) + "</div>",
        unsafe_allow_html=True,
    )

    st.write("")
    render_theme_toggle("settings")
