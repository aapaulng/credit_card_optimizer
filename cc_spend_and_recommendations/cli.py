# cc_recommender/cli.py
import sys
import subprocess
import os
import argparse
from importlib.resources import files

def main():
    parser = argparse.ArgumentParser(description="Run Credit Card Recommender Streamlit app")
    
    # Config YAML parameter with default
    parser.add_argument(
        "--config",
        type=str,
        default=files("cc_spend_and_recommendations").joinpath("configs/config.yaml"),
        help="Path to config.yaml"
    )
    
    # Credit card JSON parameter with default
    parser.add_argument(
        "--cards",
        type=str,
        default=files("cc_spend_and_recommendations").joinpath("configs/cards_details.json"),
        help="Path to credit_card.json"
    )

    args = parser.parse_args()

    # Pass paths to Streamlit via environment variables
    os.environ["CC_RECOMMENDER_CONFIG"] = os.path.abspath(args.config)
    os.environ["CC_RECOMMENDER_CARDS"] = os.path.abspath(args.cards)

    # Launch Streamlit
    ui_app_path = files("cc_spend_and_recommendations").joinpath('ui_app.py')
    subprocess.run(["streamlit", "run", ui_app_path])