from datetime import datetime, time
from pathlib import Path
import re
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Chasse aux trésors de Noël", page_icon="🎄")

# Configuration
TZ = ZoneInfo("Africa/Porto-Novo")
RELEASE_HOUR = 8
RELEASE_AT = datetime(2026, 12, 12, RELEASE_HOUR, 0, tzinfo=TZ)
CSV_PATH = Path("Challenge_date.csv")
PDF_PATH = Path("Message1.pdf")

# Initialisation de session_state
if "page" not in st.session_state:
    st.session_state.page = "home"
if "saved_text" not in st.session_state:
    st.session_state.saved_text = None
if "challenge_1_solved" not in st.session_state:
    st.session_state.challenge_1_solved = False


def go_to(page_name: str):
    st.session_state.page = page_name
    st.rerun()


@st.cache_data
def load_data(file_path: Path) -> pd.DataFrame:
    data = pd.read_csv(file_path)
    data["Date"] = pd.to_datetime(
        data["Date"],
        dayfirst=True,
        errors="raise"
    ).dt.date
    return data.sort_values("Date")


def home_page():
    st.title("🎄 Chasse aux trésors pour Noël")

    # 1. Enregistrement du prénom
    if st.session_state.saved_text is None:
        user_input = st.text_input("Entrez votre petit nom :")
        if st.button("Enregistrer") and user_input.strip():
            st.session_state.saved_text = user_input.strip()
            st.rerun()
    else:
        st.success(f"Bienvenue, {st.session_state.saved_text} !")

    # 2. Présentation
    st.markdown("""
    Bienvenue dans ce labyrinthe !

    Votre patience, votre intelligence et votre clairvoyance
    seront mises à l'épreuve au cours des prochains jours
    pour atteindre le trésor caché, protégé par le dragon.

    Non, je déconne ! 😂

    Bienvenue dans le jeu. Que l'aventure commence !
    """)

    # 3. Chargement du calendrier
    if not CSV_PATH.exists():
        st.warning("Le fichier Challenge_date.csv est introuvable pour le moment.")
        df = None
    else:
        df = load_data(CSV_PATH)

        st.subheader("📅 Calendrier des épreuves")
        colonnes_publiques = ["Date"]
        if "Challenge" in df.columns:
            colonnes_publiques.append("Challenge")

        st.dataframe(
            df[colonnes_publiques],
            hide_index=True,
            width="stretch"
        )

    # 4. Compte à rebours
    st.subheader("⏳ Prochain défi")

    @st.fragment(run_every="1s")
    def live_countdown():
        now = datetime.now(TZ)

        if df is not None and not df.empty:
            releases = [
                datetime.combine(d, time(RELEASE_HOUR, 0), tzinfo=TZ)
                for d in df["Date"]
            ]
            upcoming = [dt for dt in releases if dt > now]
        else:
            upcoming = [RELEASE_AT] if RELEASE_AT > now else []

        if not upcoming:
            st.success("Toutes les épreuves ont été publiées !")
            return

        target_dt = min(upcoming)
        remaining = target_dt - now

        days = remaining.days
        hours, remainder = divmod(remaining.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        st.caption(f"Prochaine épreuve : {target_dt.strftime('%d/%m/%Y à %H:%M')}")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Jours", days)
        c2.metric("Heures", f"{hours:02d}")
        c3.metric("Minutes", f"{minutes:02d}")
        c4.metric("Secondes", f"{seconds:02d}")

    live_countdown()

    # 5. Accès à l'aventure
    if st.session_state.saved_text:
        if st.button("Commencer l'aventure 🔐"):
            go_to("challenge_1")
    else:
        st.info("Enregistre d'abord ton petit nom pour commencer !")


def challenge_1():
    st.title("🔐 Challenge 1 — Le premier verrou")

    if st.button("⬅️ Retour à l'accueil"):
        go_to("home")

    now = datetime.now(TZ)

    if now < RELEASE_AT:
        st.info(
            "Cette énigme n'est pas encore disponible. "
            "La patience est aussi une qualité de détective !"
        )
        st.write(f"Publication prévue le {RELEASE_AT.strftime('%d/%m/%Y à %H:%M')}.")
        return

    st.markdown("""
    ### Première énigme

    Trois nombres entiers consécutifs ont une somme de 12.

    **Lesquels ?**

    Prends ton temps, réfléchis et trouve les trois nombres.
    """)

    if not st.session_state.challenge_1_solved:
        answer = st.text_input(
            "Entre les trois nombres :",
            placeholder="Exemple : 1, 2, 3"
        )

        if st.button("Valider ma réponse"):
            numbers = tuple(map(int, re.findall(r"-?\d+", answer)))
            if numbers == (3, 4, 5):
                st.session_state.challenge_1_solved = True
                st.rerun()
            else:
                st.error("Pas encore ! Essaie une autre combinaison. 😏")

    if st.session_state.challenge_1_solved:
        st.success("🎉 Bravo ! Première énigme résolue.")
        st.balloons()

        st.markdown("""
        ### 🎁 Ta première découverte

        Tu viens de débloquer ta première carte.

        Elle contient un message particulier.
        Pour la découvrir, il te faudra un dernier petit effort.

        **Ton prochain indice :**

        Le mot de passe est constitué de :

        - Une variante de ton prénom (Facebook) ;
        - Un underscore (`_`) ;
        - Les trois chiffres que tu viens de trouver collés (`abc`).

        Attention à bien respecter le format !
        """)

        if PDF_PATH.exists():
            st.pdf(PDF_PATH.read_bytes())
        else:
            st.warning("Le fichier Message1.pdf n'est pas encore dans le dossier du projet.")


# ROUTAGE
if st.session_state.page == "home":
    home_page()
elif st.session_state.page == "challenge_1":
    challenge_1()
