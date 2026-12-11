import streamlit as st 
from datetime import datetime
from zoneinfo import ZoneInfo
import re

# Chargement du calendrier
@st.cache_data
def load_data(file_path):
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
    if "saved_text" not in st.session_state:
        st.session_state.saved_text = None

    if st.session_state.saved_text is None:

        user_input = st.text_input("Entrez votre petit nom :")

        if st.button("Enregistrer") and user_input.strip():
            st.session_state.saved_text = user_input.strip()
            st.rerun()

    else:
        st.success(
            f"Bienvenue, {st.session_state.saved_text} !"
        )

    # 2. Chargement du calendrier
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
        width="stretch"
    )

    # 5. Compte à rebours
    st.subheader("⏳ Prochain défi")

    @st.fragment(run_every="1s")
    def live_countdown():

        now = datetime.now(TZ)

        releases = [
            datetime.combine(
                date,
                time(RELEASE_HOUR, 0),
                tzinfo=TZ
            )
            for date in df["Date"]
        ]

        upcoming = [
            date for date in releases if date > now
        ]

        if not upcoming:
            st.success("Toutes les épreuves ont été publiées !")
            return

        target_dt = min(upcoming)
        remaining = target_dt - now

        days = remaining.days
        hours, remainder = divmod(remaining.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        st.caption(
            f"Prochaine épreuve : "
            f"{target_dt.strftime('%d/%m/%Y à %H:%M')}"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Jours", days)
        c2.metric("Heures", f"{hours:02d}")
        c3.metric("Minutes", f"{minutes:02d}")
        c4.metric("Secondes", f"{seconds:02d}")

    live_countdown()

    # 6. Accès à l'aventure
    if st.session_state.saved_text:

        if st.button("Commencer l'aventure 🔐"):
            go_to("challenge_1")

    else:
        st.info("Enregistre d'abord ton petit nom pour commencer !")

def challenge_1():
    st.title("🔐 Challenge 1 — Le premier verrou")

    now = datetime.now(TZ)

    # Vérification de la date
    if now < RELEASE_AT:

        st.info(
            "Cette énigme n'est pas encore disponible. "
            "La patience est aussi une qualité de détective !"
        )

        st.write(
            f"Publication prévue le "
            f"{RELEASE_AT.strftime('%d/%m/%Y à %H:%M')}."
        )
        return

    # --------------------------------
    # ENIGME
    # --------------------------------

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

            numbers = tuple(
                map(int, re.findall(r"-?\d+", answer))
            )

            if numbers == (3, 4, 5):

                st.session_state.challenge_1_solved = True
                st.rerun()

            else:
                st.error("Pas encore ! Essaie une autre combinaison. 😏")

    # --------------------------------
    # PREMIERE RECOMPENSE
    # --------------------------------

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
    - Les trois chiffres que tu viens de trouver.

    Attention à bien respecter le format !
    """)
    with open("Message1.pdf", "rb") as pdf_file:
        pdf_bytes = pdf_file.read()
    st.pdf(pdf_bytes)

    challenge_1()

# ROUTAGE
if st.session_state.page == "home":
    home_page()

elif st.session_state.page == "challenge_1":
    challenge_1()
