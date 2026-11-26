import streamlit as st
from importlib.metadata import version, PackageNotFoundError
from packaging.version import Version

import database as db
import ui

_MIN_STREAMLIT_VERSION = "1.39.0"

try:
    _installed_version = version("streamlit")
except PackageNotFoundError:
    _installed_version = "0.0.0"

if Version(_installed_version) < Version(_MIN_STREAMLIT_VERSION):
    st.error(
        f"Versão do Streamlit desatualizada.\n\n"
        f"Este app precisa do Streamlit **{_MIN_STREAMLIT_VERSION} ou mais recente** "
        f"(o parâmetro `key` de `st.container` só existe a partir daí), mas a versão "
        f"instalada é **{_installed_version}**.\n\n"
        f"Para corrigir, rode no terminal (no mesmo ambiente Python usado para "
        f"executar este app):\n\n"
        f"```\npip install --upgrade streamlit\n```\n\n"
        f"Se você usa o Anaconda e o comando acima não resolver, tente:\n\n"
        f"```\npip install --upgrade --user streamlit\n```\n\n"
        f"Depois, feche este terminal, abra um novo e rode `streamlit run main.py` "
        f"novamente."
    )
    st.stop()

st.set_page_config(
    page_title="Cofre de Senhas",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

ui.inject_css()

try:
    db.init_db()
except Exception as exc:
    st.error(
        f"Não foi possível conectar ao MySQL do XAMPP.\n\n"
        f"Detalhe técnico: {exc}\n\n"
        f"Verifique se:\n\n"
        f"- O módulo **MySQL** está com status verde (ligado) no painel do XAMPP;\n"
        f"- Host: `{db.DB_HOST}`, porta: `{db.DB_PORT}`, usuário: `{db.DB_USER}`;\n"
        f"- Se você definiu senha para o usuário `root` do MySQL, exporte a variável "
        f"`DB_PASSWORD` com essa senha antes de rodar o app."
    )
    st.stop()

if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not db.is_initialized():
    ui.render_setup()
elif not st.session_state["authenticated"]:
    ui.render_login()
else:
    ui.render_app()
