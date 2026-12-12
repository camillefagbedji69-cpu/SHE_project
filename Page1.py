from datetime import datetime, time
from pathlib import Path
import re
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Chasse aux trésors de Noël", page_icon="🎄")

# Configuration
TZ = ZoneInfo("Africa/Porto-Novo")
CSV_PATH = Path("Challenge_date.csv")
CHRISTMAS_VIDEO_URL = "https://youtu.be/yXQViqx6GMY?si=2ye379erF1kEolRw"

RELEASE_HOUR = 8
RELEASE_AT_1 = datetime(2026, 12, 13, RELEASE_HOUR, 0, tzinfo=TZ)
RELEASE_AT_2 = datetime(2026, 12, 16, RELEASE_HOUR, 0, tzinfo=TZ)
RELEASE_AT_3 = datetime(2026, 12, 19, RELEASE_HOUR, 0, tzinfo=TZ)
RELEASE_AT_4 = datetime(2026, 12, 22, RELEASE_HOUR, 0, tzinfo=TZ)
RELEASE_AT_5 = datetime(2026, 12, 25, RELEASE_HOUR, 0, tzinfo=TZ)

# Rendus (PDF, images et médias)
PDF_PATH_1 = Path("Message1.pdf")
PDF_PATH_2 = Path("Message2.pdf")
IMG_PATH_3 = Path("Photo1.png")
PDF_PATH_4 = Path("Message4.pdf")
CARD_PATH_5 = Path("Message5.pdf")

# Lecture des paramètres d'URL au chargement
query_name = st.query_params.get("joueur", "").strip()
query_solved_raw = st.query_params.get("valides", "")
query_solved_ids = {
    int(x) for x in query_solved_raw.split(",") if x.strip().isdigit()
}

# Initialisation unique de session_state
defaults = {
    "page": "home",
    "saved_text": query_name if query_name else None,
    "challenge_1_solved": 1 in query_solved_ids,
    "challenge_2_solved": 2 in query_solved_ids,
    "challenge_3_solved": 3 in query_solved_ids,
    "challenge_4_solved": 4 in query_solved_ids,
    "challenge_5_solved": 5 in query_solved_ids,
}
for key, default_val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = default_val


def sync_progress_to_url():
    """Met à jour l'URL avec le prénom et les numéros de challenges résolus."""
    if st.session_state.saved_text:
        st.query_params["joueur"] = st.session_state.saved_text

    solved_nums = [
        str(i)
        for i in range(1, 6)
        if st.session_state.get(f"challenge_{i}_solved", False)
    ]
    if solved_nums:
        st.query_params["valides"] = ",".join(solved_nums)
    elif "valides" in st.query_params:
        del st.query_params["valides"]


def go_to(page_name: str):
    st.session_state.page = page_name
    st.rerun()


@st.cache_data
def load_data(file_path: Path) -> pd.DataFrame:
    data = pd.read_csv(file_path)
    data["Date"] = pd.to_datetime(
        data["Date"],
        dayfirst=True,
        errors="raise",
    ).dt.date
    return data.sort_values("Date")


def home_page():
    st.title("🎄 Chasse aux trésors pour Noël")

    # 1. Enregistrement du prénom
    if st.session_state.saved_text is None:
        user_input = st.text_input("Entrez votre petit nom :")
        if st.button("Enregistrer") and user_input.strip():
            st.session_state.saved_text = user_input.strip()
            sync_progress_to_url()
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
            width="stretch",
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
            all_releases = [
                RELEASE_AT_1,
                RELEASE_AT_2,
                RELEASE_AT_3,
                RELEASE_AT_4,
                RELEASE_AT_5,
            ]
            upcoming = [dt for dt in all_releases if dt > now]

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
        st.subheader("🗺️ Accès aux épreuves")
        cols = st.columns(5)
        labels = [
            ("Challenge 1 🔐", "challenge_1"),
            ("Challenge 2 🧩", "challenge_2"),
            ("Challenge 3 ✨", "challenge_3"),
            ("Challenge 4 🎁", "challenge_4"),
            ("Challenge 5 🏆", "challenge_5"),
        ]
        for col, (label, target_page) in zip(cols, labels):
            with col:
                if st.button(label, use_container_width=True):
                    go_to(target_page)
    else:
        st.info("Enregistre d'abord ton petit nom pour commencer !")


def challenge_1():
    st.title("🔐 Challenge 1 — Le premier verrou")

    if st.button("⬅️ Retour à l'accueil"):
        go_to("home")

    now = datetime.now(TZ)

    if now < RELEASE_AT_1:
        st.info(
            "Cette énigme n'est pas encore disponible. "
            "La patience est aussi une qualité de détective !"
        )
        st.write(f"Publication prévue le {RELEASE_AT_1.strftime('%d/%m/%Y à %H:%M')}.")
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
            placeholder="Exemple : 1, 2, 3",
        )

        if st.button("Valider ma réponse"):
            numbers = tuple(map(int, re.findall(r"-?\d+", answer)))
            if numbers == (3, 4, 5):
                st.session_state.challenge_1_solved = True
                sync_progress_to_url()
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

        if PDF_PATH_1.exists():
            pdf_data = PDF_PATH_1.read_bytes()
            st.download_button(
                label="📥 Télécharger / Ouvrir la carte (Message1.pdf)",
                data=pdf_data,
                file_name="Message1.pdf",
                mime="application/pdf",
            )
            if hasattr(st, "pdf"):
                try:
                    st.pdf(pdf_data)
                except Exception:
                    st.info("Aperçu PDF indisponible dans ce navigateur ; utilise le bouton ci-dessus.")
        else:
            st.warning("Le fichier Message1.pdf est introuvable dans le dépôt.")

        if st.button("Aller au Challenge 2 ➡️"):
            go_to("challenge_2")


def challenge_2():
    st.title("🔐 Challenge 2 — Le second verrou")

    if st.button("⬅️ Retour à l'accueil"):
        go_to("home")

    now = datetime.now(TZ)

    if now < RELEASE_AT_2:
        st.info(
            "Cette énigme n'est pas encore disponible. "
            "La patience est aussi une qualité de détective !"
        )
        st.write(f"Publication prévue le {RELEASE_AT_2.strftime('%d/%m/%Y à %H:%M')}.")
        return

    st.markdown("""
    ### Deuxième énigme

    Quel nombre vient ensuite : 2, 3, 5, 8, 13… ?
    """)

    if not st.session_state.challenge_2_solved:
        answer = st.text_input(
            "Entre le nombre qui vient ensuite :",
            placeholder="Exemple : 17",
        )

        if st.button("Valider ma réponse"):
            numbers = tuple(map(int, re.findall(r"-?\d+", answer)))
            if 21 in numbers:
                st.session_state.challenge_2_solved = True
                sync_progress_to_url()
                st.rerun()
            else:
                st.error("Pas encore ! Essaie un autre chiffre. 😏")

    if st.session_state.challenge_2_solved:
        st.success("🎉 Bravo ! Deuxième énigme résolue.")
        st.balloons()

        st.markdown("""
        ### 🎁 Ta deuxième découverte

        Tu viens de débloquer ta deuxième carte.

        Elle contient un message particulier.
        Pour la découvrir, il te faudra un dernier petit effort.

        **Ton prochain indice :**

        Le mot de passe est la série précédente avec le dernier chiffre (`235813?`).
        """)

        password = st.text_input("Entrez le mot de passe")
        if password.strip() == "23581321":
            st.markdown(
                "Rendez-vous sur ce lien pour votre surprise : "
                "[Voir la surprise](https://youtu.be/zjCNV0_ycSI?si=T9BrO4t-ViOF1Rhp)"
            )
            if PDF_PATH_2.exists():
                pdf_2_data = PDF_PATH_2.read_bytes()
                st.download_button(
                    label="📥 Télécharger / Ouvrir la carte (Message2.pdf)",
                    data=pdf_2_data,
                    file_name="Message2.pdf",
                    mime="application/pdf",
                )
        elif password.strip():
            st.warning("Veuillez réessayer")

        if st.button("Aller au Challenge 3 ➡️"):
            go_to("challenge_3")


def challenge_3():
    st.title("🔐 Challenge 3 — Le troisième verrou")

    if st.button("⬅️ Retour à l'accueil"):
        go_to("home")

    now = datetime.now(TZ)

    if now < RELEASE_AT_3:
        st.info(
            "Je te vois. Sois patiente, ton trésor germe comme une graine sous terre."
        )
        st.write(f"Publication prévue le {RELEASE_AT_3.strftime('%d/%m/%Y à %H:%M')}.")
        return

    st.markdown("""
    ### Troisième énigme
    Je suis une petite forêt qui pousse dans l'eau. Mes racines sont dans des lagunes ou des lacs.
    Qui suis-je ?
    """)

    if not st.session_state.challenge_3_solved:
        answer = st.text_input("Ta réponse :", placeholder="Écris ta réponse ici...")
        if st.button("Valider ma réponse"):
            if answer.strip().lower() in {"mangrove", "mangroves"}:
                st.session_state.challenge_3_solved = True
                sync_progress_to_url()
                st.rerun()
            else:
                st.error("Pas encore ! Réessaie. 😏")

    if st.session_state.challenge_3_solved:
        st.success("🎉 Bravo ! Troisième énigme résolue.")
        st.balloons()

        if IMG_PATH_3.exists():
            st.image(IMG_PATH_3, caption="Photo 1")
            st.markdown("""
            *DD* : Moi je veux te voir ! 😭

            *Boris* : Très bien, je vais arranger ça !
            """)
        else:
            st.info("Rendu du Challenge 3 à compléter (image, PDF ou lien).")

        if st.button("Aller au Challenge 4 ➡️"):
            go_to("challenge_4")


def challenge_4():
    st.title("🔐 Challenge 4 — Le quatrième verrou")

    if st.button("⬅️ Retour à l'accueil"):
        go_to("home")

    now = datetime.now(TZ)

    if now < RELEASE_AT_4:
        st.info("Cette énigme n'est pas encore disponible. La patience est aussi une qualité de détective !")
        st.write(f"Publication prévue le {RELEASE_AT_4.strftime('%d/%m/%Y à %H:%M')}.")
        return

    st.markdown("""
    ### Quatrième énigme
    _Macte **a**nimo, generose p**u**er ! sic itur **a**d astra_

    Courage noble enfant ! C'est ainsi qu'on s'élève ve**r**s les étoiles.
    """)

    if not st.session_state.challenge_4_solved:
        answer = st.text_input("Ta réponse :", placeholder="Écris ta réponse ici...")
        if st.button("Valider ma réponse"):
            if answer.strip().lower() == "aura":
                st.session_state.challenge_4_solved = True
                sync_progress_to_url()
                st.rerun()
            else:
                st.error("Pas encore ! Réessaie. 😏")

    if st.session_state.challenge_4_solved:
        st.success("🎉 Bravo ! Quatrième énigme résolue.")
        st.balloons()

        if PDF_PATH_4.exists():
            pdf_4_data = PDF_PATH_4.read_bytes()
            st.download_button(
                label="📥 Télécharger / Ouvrir la carte (Message4.pdf)",
                data=pdf_4_data,
                file_name="Message4.pdf",
                mime="application/pdf",
            )
        else:
            st.info("🎁 Rendu du Challenge 4 à ajouter ici (message, lien ou carte).")

        if st.button("Aller au Challenge 5 ➡️"):
            go_to("challenge_5")


def challenge_5():
    st.title("🏆 Challenge 5 — Le trésor de Noël")

    if st.button("⬅️ Retour à l'accueil"):
        go_to("home")

    now = datetime.now(TZ)

    if now < RELEASE_AT_5:
        st.info("La dernière étape n'a pas encore sonné !")
        st.write(f"Publication prévue le {RELEASE_AT_5.strftime('%d/%m/%Y à %H:%M')}.")
        return

    st.markdown("""
    ### Cinquième énigme
    Bienvenu au tout dernier défi. Du chemin a été parcouru depuis le premier challenge jusqu'à celui-ci.
    Cette fois-ci, traduisez le message suivant :

    **A, B, C, D, E, F, G, H, I, J, K, M, N, O, P, Q, R, S, T, V, W, X, Y, Z**.

    Indice : Regardez la lettre manquante.
    """)

    if not st.session_state.challenge_5_solved:
        answer = st.text_input("Ta réponse finale :", placeholder="Écris ta réponse ici...")
        if st.button("Valider ma réponse finale"):
            if answer.strip().lower() in {"noël", "noel"}:
                st.session_state.challenge_5_solved = True
                sync_progress_to_url()
                st.rerun()
            else:
                st.error("Pas encore ! Réessaie. 🎄")
                
        if st.session_state.challenge_5_solved:
            st.success("🎄 Bravo ! Tu as terminé la chasse aux trésors de Noël !")
            st.snow()
            st.balloons()
            if CARD_PATH_5.exists():
                if CARD_PATH_5.suffix.lower() == ".pdf":
                    st.download_button(
                    label="📥 Télécharger la carte de Noël",
                    data=CARD_PATH_5.read_bytes(),
                    file_name=CARD_PATH_5.name,
                    mime="application/pdf",
                )
                    else:
                        st.image(CARD_PATH_5, caption="Joyeux Noël !")

        st.markdown("🎁 Pour clôturer cette chasse aux trésors en musique :")
        st.link_button(
            "🎶 Ouvrir la surprise musicale de Noël",
            CHRISTMAS_VIDEO_URL,)


# ROUTAGE
pages = {
    "home": home_page,
    "challenge_1": challenge_1,
    "challenge_2": challenge_2,
    "challenge_3": challenge_3,
    "challenge_4": challenge_4,
    "challenge_5": challenge_5,
}
pages.get(st.session_state.page, home_page)()


def reset_progress():
    """Réinitialise la session et efface les paramètres de progression dans l'URL."""
    for key in ("joueur", "valides"):
        if key in st.query_params:
            del st.query_params[key]

    st.session_state.page = "home"
    st.session_state.saved_text = None
    for i in range(1, 6):
        st.session_state[f"challenge_{i}_solved"] = False

    st.rerun()


with st.expander("🛠️ Réinitialisation (tests)"):
    st.caption("Efface le prénom, les énigmes validées et les paramètres de l'URL.")
    if st.button("Réinitialiser la progression"):
        reset_progress()

if st.button("🔄 Actualiser le calendrier"):
    st.cache_data.clear()
    st.rerun()
