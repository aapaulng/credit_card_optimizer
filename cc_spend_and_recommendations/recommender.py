from .lp_model import optimize_card

def recommend(cards,spend_by_category,categories_that_cant_go_others,categories_that_can_stack):
    return optimize_card(cards,spend_by_category,categories_that_cant_go_others,categories_that_can_stack)
