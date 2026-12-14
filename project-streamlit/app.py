
import streamlit as st
import pandas as pd
import random

# ==========================================
# 1. PAGE SETUP
# ==========================================

st.set_page_config(
    page_title="Galactic Defender Gaming Hub",
    page_icon="🚀",
    layout="wide"
)

# ==========================================
# 2. MEMORY
# ==========================================

if "username" not in st.session_state:
    st.session_state.username = "Player1"

if "scores" not in st.session_state:
    st.session_state.scores = []

if "games_played" not in st.session_state:
    st.session_state.games_played = 0

if "total_score" not in st.session_state:
    st.session_state.total_score = 0

if "level" not in st.session_state:
    st.session_state.level = 1

# ==========================================
# 3. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #090b18;
    color: white;
}

section[data-testid="stSidebar"] {
    background-color: #11152a;
}

h1, h2, h3 {
    color: #00e5ff !important;
}

.stButton button {
    background: linear-gradient(90deg, #673ab7, #00bcd4);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: bold;
    width: 100%;
}

.stButton button:hover {
    background: linear-gradient(90deg, #00bcd4, #673ab7);
    color: white;
}

div[data-testid="stMetric"] {
    background-color: #151b35;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #303d66;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 4. SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🚀 GALACTIC HUB")

    st.caption("PRO GAMING DASHBOARD")

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Player Profile",
            "Leaderboard",
            "Statistics",
            "About Game"
        ]
    )

    st.divider()

    st.write("### Player Settings")

    username = st.text_input(
        "Player Name",
        value=st.session_state.username
    )

    if username.strip():
        st.session_state.username = username.strip()

    st.divider()

    st.caption("GALACTIC DEFENDER v1.0")

# ==========================================
# 5. DASHBOARD
# ==========================================

if page == "Dashboard":

    st.title("🚀 GALACTIC DEFENDER")

    st.caption(
        "Welcome to your professional gaming command center."
    )

    st.markdown("---")

    st.subheader(
        f"Welcome, {st.session_state.username}! 🎮"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Games Played",
        st.session_state.games_played
    )

    col2.metric(
        "Total Score",
        st.session_state.total_score
    )

    best = max(
        [s["score"] for s in st.session_state.scores],
        default=0
    )

    col3.metric(
        "Best Score",
        best
    )

    st.markdown("---")

    st.subheader("🎯 Quick Score Entry")

    st.write(
        "Record your Space Shooter game results here."
    )

    with st.form("score_form"):

        game_score = st.number_input(
            "Enter your game score",
            min_value=0,
            max_value=100000,
            value=100,
            step=10
        )

        difficulty = st.selectbox(
            "Select Difficulty",
            ["Easy", "Medium", "Hard", "Expert"]
        )

        submitted = st.form_submit_button(
            "🚀 SUBMIT SCORE"
        )

        if submitted:

            st.session_state.scores.append({
                "player": st.session_state.username,
                "score": game_score,
                "difficulty": difficulty
            })

            st.session_state.games_played += 1

            st.session_state.total_score += game_score

            st.success("Score submitted successfully!")

    st.markdown("---")

    st.subheader("🏆 Recent Game Results")

    if st.session_state.scores:

        recent = pd.DataFrame(
            st.session_state.scores[-5:][::-1]
        )

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Play your first game and submit your score!")

# ==========================================
# 6. PLAYER PROFILE
# ==========================================

elif page == "Player Profile":

    st.title("👤 PLAYER PROFILE")

    st.markdown("### Player Information")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### 🎮")

        st.subheader(
            st.session_state.username
        )

        st.write("Player Status: Active")

        st.write("Game: Galactic Defender")

    with col2:

        st.metric(
            "Games Played",
            st.session_state.games_played
        )

        st.metric(
            "Total XP",
            st.session_state.total_score
        )

    st.divider()

    st.subheader("Player Achievements")

    if st.session_state.total_score >= 1000:
        st.success("🏅 Space Warrior Achievement Unlocked!")

    if st.session_state.total_score >= 5000:
        st.success("👑 Galactic Master Achievement Unlocked!")

    if st.session_state.games_played >= 10:
        st.success("🔥 Dedicated Player Achievement Unlocked!")

    if st.session_state.games_played == 0:
        st.info("Submit your first score to unlock achievements.")

# ==========================================
# 7. LEADERBOARD
# ==========================================

elif page == "Leaderboard":

    st.title("🏆 GLOBAL LEADERBOARD")

    if st.session_state.scores:

        leaderboard = pd.DataFrame(
            st.session_state.scores
        )

        leaderboard = leaderboard.sort_values(
            by="score",
            ascending=False
        ).reset_index(drop=True)

        leaderboard.index += 1

        st.dataframe(
            leaderboard,
            use_container_width=True
        )

        winner = leaderboard.iloc[0]

        st.success(
            f"🥇 Top Player: {winner['player']} "
            f"with {winner['score']} points!"
        )

    else:

        st.info(
            "No scores available yet. Submit your first score!"
        )

# ==========================================
# 8. STATISTICS
# ==========================================

elif page == "Statistics":

    st.title("📊 GAME STATISTICS")

    scores = [
        item["score"]
        for item in st.session_state.scores
    ]

    if scores:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Highest Score",
            max(scores)
        )

        col2.metric(
            "Average Score",
            round(sum(scores) / len(scores), 2)
        )

        col3.metric(
            "Lowest Score",
            min(scores)
        )

        st.subheader("Score History")

        chart_data = pd.DataFrame({
            "Game": range(1, len(scores) + 1),
            "Score": scores
        })

        st.line_chart(
            chart_data,
            x="Game",
            y="Score"
        )

    else:

        st.info(
            "Play some games to generate statistics."
        )

# ==========================================
# 9. ABOUT GAME
# ==========================================

elif page == "About Game":

    st.title("🌌 ABOUT GALACTIC DEFENDER")

    st.write("""
    Galactic Defender is an arcade-style space shooter game.

    Your mission is to defend the galaxy from enemy spaceships.

    ### Game Features

    - Multiple difficulty levels
    - Enemy spaceship battles
    - Laser shooting
    - Power-ups
    - Boss battles
    - Player scoring system
    - High-score tracking

    ### Controls

    - Arrow Keys: Move
    - SPACE: Shoot
    - P: Pause

    ### Developer

    Developed as a Buildathon 2 project.
    """)

    st.success(
        "Ready to defend the galaxy? 🚀"
    )

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.caption(
    "GALACTIC DEFENDER | BUILDATHON 2 | POWERED BY PYTHON & STREAMLIT"
)
