import streamlit as st
import json
import yaml
import os
import numpy as np
import math
import pandas as pd
from cc_spend_and_recommendations.recommender import recommend

# Load config.yaml
config_path = os.environ.get("CC_RECOMMENDER_CONFIG", "config.yaml")
if os.path.exists(config_path):
    with open(config_path, "r") as f:
        CONFIG = yaml.safe_load(f)
else:
    CONFIG = {}

# Load credit_cards.json
cards_path = os.environ.get("CC_RECOMMENDER_CARDS", "cards_details.json")
if os.path.exists(cards_path):
    with open(cards_path, "r") as f:
        CARDS = json.load(f)
else:
    CARDS = []

st.title("Credit Card Recommendation Engine")
st.set_page_config(layout="wide")

with st.container():
    st.subheader("Enter Your Monthly Spending")

    # +Dynamic categories – these can be extended later
    spending = {}
    categories = list(set([cat for card in CARDS for cat in card['rates']]  \
        + [stack for stack in CONFIG['categories_that_can_stack']] \
        + np.array([val for key,val in CONFIG['categories_that_can_stack'].items()]).flatten().tolist()))

    nrows = math.floor(len(categories) / 5) + 1

    for row in range(nrows):
        cols = st.columns(5)
        for col in range(5):
            idx = row*5+col
            with cols[col]:
                if idx < len(categories):
                    spending[categories[idx]] = st.number_input(f"{categories[idx].capitalize()} Spend (RM)", min_value=0, value=0)


# Card Details
single_layer = categories + ['min_spend_for_rebate']
double_layer = ['rates','rebate_caps','min_spend_category_for_rebate']

card_df = pd.DataFrame(columns=single_layer)

for cdict in CARDS:
     for col in single_layer:
        cname = cdict.get('name')
        if col in categories:
            offer_dtls = {}
            for subcol in double_layer:
                subval = cdict.get(subcol,{})
                if subval:
                    print(subval)
                    offer_dtls[subcol] = subval.get(col,0)  

            print(cname,col,offer_dtls)
            card_df.loc[cname,col] = json.dumps(offer_dtls)

        else:
            val = cdict.get(col)
            card_df.loc[cname,col] = val


card_df = card_df.style.map(lambda x: f"background-color: {'green' if len(str(x)) > 30 else 'red'} ")
#card_df = card_df.T

st.subheader("Credit Card Rebate and Capping Details")
st.dataframe(card_df)


print(spending)

categories_that_cant_go_others = CONFIG['categories_that_cant_go_others']
categories_that_can_stack = CONFIG['categories_that_can_stack']

result = recommend(CARDS, spending,categories_that_cant_go_others,categories_that_can_stack)
st.success("Recommendation complete!")

st.write("### 🥇 Best Card")
st.write(result[0])

# st.write("### 💰 Estimated Monthly Value")
# st.write(f"RM {result['cashback_value']:.2f}")
# 


# if uploaded:
#     cards = json.load(uploaded)

#     if st.button("Recommend"):
#         result = recommend(cards["cards"], spending)
#         st.success("Recommendation complete!")

#         st.write("### 🥇 Best Card")
#         st.write(result["best_card"])

#         st.write("### 💰 Estimated Monthly Value")
#         st.write(f"RM {result['cashback_value']:.2f}")