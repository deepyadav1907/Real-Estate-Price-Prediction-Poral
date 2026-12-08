import streamlit as st
from database.prediction_db import get_user_predictions


def show_prediction_history(user_id):

    st.title("Prediction History")

    history = get_user_predictions(user_id)

    if not history:

        st.info("No predictions found.")

        return

    st.dataframe(history, use_container_width=True)