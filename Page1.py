
import streamlit as st
from datetime import datetime, time
from zoneinfo import ZoneInfo
import pandas as pd

# Configuration
st.set_page_config(
    page_title="Chasse aux trésors de Noël",
    page_icon="🎄",
    layout="wide"
)

TZ = ZoneInfo("Africa/Porto-Novo")
RELEASE_HOUR = 8

if "page" not in st.session_state:
    st.session_state.page = "home"

if "challenge_1_solved" not in st.session_state:
    st.session_state.challenge_1_solved = False


def go_to(page):
    st.session_state.page = page
    st.rerun()

def home_page():

    st.title("🎄 Chasse aux trésors pour Noël")
    # 1. Enregistrement du prénom
    if "saved_text" not in st.session_state:
        st.session_state.saved_text = None

    if st.session_state.saved_text is None:
        user_input = st.text_input("Entrez votre petit nom :")
        
        if st.button("Enregistrer") and user_input.strip():
            st.session_state.saved_text = user_input.strip()
            st.rerun()
    else:
        st.success(f"Bienvenue, {st.session_state.saved_text} !")

# 2. Chargement du calendrier
    @st.cache_data
    def load_data(file_path):
        data = pd.read_csv(file_path)
        data["Date"] = pd.to_datetime(data["Date"], dayfirst=True, errors="raise").dt.date
        return data.sort_values("Date")

    df = load_data("Challenge_date.csv")

# 3. Présentation
    st.markdown("""
    Bienvenue dans ce labyrinthe !

Votre patience, votre intelligence et votre clairvoyance
seront mises à l'épreuve au cours des prochains jours
pour atteindre le trésor caché, protégé par le dragon.

Non, je déconne ! 😂

Bienvenue dans le jeu. Que l'aventure commence !
""")

# 4. Calendrier public
    st.subheader("📅 Calendrier des épreuves")

    colonnes_publiques = ["Date"]

    if "Challenge" in df.columns:
        colonnes_publiques.append("Challenge")

    st.dataframe(
        df[colonnes_publiques],
        hide_index=True,
        width="stretch")

# 5. Compte à rebours dynamique
    st.subheader("⏳ Prochain défi")

    @st.fragment(run_every="1s")
    def live_countdown():

        now = datetime.now(TZ)

    # Dates de publication
        releases = [
            datetime.combine(
            date,
            time(RELEASE_HOUR, 0),
            tzinfo=TZ
        )
        for date in df["Date"]]

    # Prochaine publication
        upcoming = [date for date in releases if date > now]

        if not upcoming:
            st.success("Toutes les épreuves ont été publiées !")
            return
        target_dt = min(upcoming)
        remaining = target_dt - now

        days = remaining.days
        hours, remainder = divmod(remaining.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        st.caption(
            f"Prochaine épreuve : {target_dt.strftime('%d/%m/%Y à %H:%M')}")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Jours", days)
        c2.metric("Heures", f"{hours:02d}")
        c3.metric("Minutes", f"{minutes:02d}")
        c4.metric("Secondes", f"{seconds:02d}")

    live_countdown()

    if st.button("Commencer l'aventure 🔐"):
        go_to("challenge_1")

