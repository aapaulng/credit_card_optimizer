from cc_spend_and_recommendations.recommender import recommend

# Special case
categories_that_must_spend_as_whole = []
categories_that_cant_go_others = ['topup']

# By default everything can stacked into others|
categories_that_can_stack = {
   'ewallet':['grab','lazada','shopee','boost','tng']
}

# total spend by category you want to allocate
spend_by_category = {
'grab':100,
'grocery': 10,
'petrol': 280,
'dining': 1000,
'lazada': 1000,
'shopee': 1000,
'spaylater':200,
'topup': 5000,
'other': 500,
'ewallet':0
}

cards = [
{
    'name': 'UOB One',
    'rates': {'grab':0.1,
              'grocery': 0.1,
              'dining': 0.1,
              'petrol': 0.1,
              'other': 0.002},
    'rebate_caps': {'grab':10,
             'grocery': 10,
             'dining': 10,
             'petrol': 10,
             'other': 9999}, # per-category cap on card
    'min_spend_for_rebate': 1250, # if total on this card >= this, get rebate_amount
},
{
    'name': 'RHB Shell Visa',
    'rates': {'grocery': 0.05,
              'petrol': 0.12,
              'ewallet':0.05,
              'topup': 0,
              'other': 0.002},
    'rebate_caps': {'grocery': 10,
             'petrol': 30,
             'ewallet': 10,
             'topup': 5000,
             'other': 9999}, # per-category cap on card
    'min_spend_category_for_rebate': {'grocery': 250,
                                     'ewallet': 500,
                                     'other': 500}, # if total on this card >= this, get rebate_amount
    'min_spend_for_rebate': 3000, # if total on this card >= this, get rebate_amount
},
{
    'name': 'RHB World Master',
    'rates': {'dining': 0.06,
              'petrol': 0.06,
              'topup': 0,
              'other': 0.002},
    'rebate_caps': {'dining': 30,
             'petrol': 30,
             'topup': 5000,
             'other': 9999}, # per-category cap on card
    'min_spend_for_rebate': 3500, # if total on this card >= this, get rebate_amount
},
{
    'name': 'Maybank Ikhwan AMEX Platinum',
    'rates': {'spaylater': 0.08,
              'other': 0.001},
    'rebate_caps': {'spaylater': 50,
             'other': 9999}, # per-category cap on card
},
]


recommend(cards,spend_by_category,categories_that_cant_go_others,categories_that_can_stack)