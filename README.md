[project]
name = "cc-recommender"
version = "0.1.0"
description = "Credit card recommendation engine using LP + Streamlit UI"
authors = [{name="Paul Ng"}]
dependencies = [
    "streamlit",
    "pulp"
]

[project.scripts]
cc-recommender = "cc_recommender.ui_app:main"
