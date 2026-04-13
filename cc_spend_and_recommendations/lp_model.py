import pulp
from pprint import pprint


def optimize_card(cards,
                  spend_by_category,
                  categories_that_cant_go_others,
                  categories_that_can_stack):
    """
    cards : list of cards and their json info
    spend_by_category : list of spending by category
    categories_that_cant_go_others: Ex. ['topup']
    categories_that_can_stack = Ex. {'ewallet':['grab','lazada',
                                                'shopee','boost','tng']}
    """

    # Create problem
    prob = pulp.LpProblem('Credit_Card_Rebate_Optimizer', pulp.LpMaximize)

    # convenience lists
    card_names = [c['name'] for c in cards]
    categories = list(spend_by_category.keys())

    # Big M for linking binary variables. Use sum of all spends as safe M
    bigM = sum(spend_by_category.values())

    ############### Variables ##################
    # Create X variables
    x = {}
    for cdict in cards:
        cname = cdict.get('name')
        x[cname] = {}
        for cat in cdict['rates']:
            x[cname][cat] = pulp.LpVariable(f'x_{cname.replace(" ","_")}_{cat}', lowBound=0, cat='Continuous')

    # Binary y for card activation
    y = pulp.LpVariable.dicts(f'y_activate_card',card_names,lowBound=0, upBound=1, cat='Binary')

    # Binary z for rebate attainment per category per card
    z = pulp.LpVariable.dicts('z_rebate',(card_names, categories), lowBound=0, cat='Continuous')
    # Clean Up Z
    for cname,cat in x.items():
        left_over = dict(filter(lambda item: item[0] in x[cname].keys(), z[cname].items()))
        z[cname] = left_over
        
    # Activate to active per card per category rebate
    act = pulp.LpVariable.dicts('act',(card_names, categories), lowBound=0, upBound=1, cat='Binary')
    # Clean Up Act
    for cname,cat in x.items():
        left_over = dict(filter(lambda item: item[0] in x[cname].keys(), act[cname].items()))
        act[cname] = left_over

    ############### Objectives Function ##################
    # Objective: sum of (rate*amount) 
    objective_terms = []

    for cdict in cards:
        cname = cdict.get('name')
        rates = cdict.get('rates',{})

        for cat in categories:
            if cat not in x[cname].keys():
                continue

            objective_terms.append(z[cname][cat])
            annual_fee = cdict.get('annual_fee', 0.0) or 0.0

        # Minum off annual fee    
        if annual_fee != 0.0:
            objective_terms.append(-annual_fee/12 * y[cname])

    prob += pulp.lpSum(objective_terms), 'Total_Rebate'

    #Penalty on spending
    lambda_penalty = 0.00000000001  # tweak this value; higher = spend less aggressively
    total_spend = pulp.lpSum(x[c][cat] for c in card_names for cat in categories if cat in x[c].keys())
    prob += pulp.lpSum(objective_terms) - lambda_penalty * total_spend, 'Rebate_minus_SpendingPenalty'

    ############### Constraints ##################
    # Constraint 1: Link total spendings
    for cat in categories:
        # print()
        # print(cat)
        cat_list = []

        for cname in card_names:
            # print()
            # print(cname)

            tier_2_matched = {}
            for stacked_key, stacked_items in categories_that_can_stack.items():
                # print(stacked_key,stacked_items)
                if cat in stacked_items and stacked_key in x[cname].keys():
                    tier_2_matched[cat] = stacked_key
            # print(tier_2_matched)

            if cat in categories_that_cant_go_others and cat in x[cname].keys():
                cat_list.append(x[cname][cat])
            elif cat in categories_that_cant_go_others:
                pass
            elif cat == 'other':
                cat_list.append(x[cname]['other'])
            elif cat in x[cname].keys():
                cat_list.append(x[cname][cat])
                cat_list.append(x[cname]['other'])
            elif cat in tier_2_matched.keys():
                cat_list.append(x[cname][tier_2_matched[cat]])
                cat_list.append(x[cname]['other'])
            else:
                cat_list.append(x[cname]['other'])

        # print('cat_list')
        # print(cat_list)
        if cat in categories_that_cant_go_others:
            modifiedBigM = spend_by_category[cat]
        else:
            modifiedBigM = bigM - sum([spend_by_category[cat] for cat in categories_that_cant_go_others])

        # prob += pulp.lpSum(cat_list) >= spend_by_category[cat], f'Cat_Spend_lower_{cat}'
        prob += pulp.lpSum(cat_list) <= modifiedBigM, f'Cat_Spend_upper_{cat}'

    # Constrain 1.1: Make sure same category does not goes over
    for cat in categories:
        # print()
        # print(cat)
        cat_list = []

        for cname in card_names:
            # print()
            # print(cname)

            tier_2_matched = {}
            for stacked_key, stacked_items in categories_that_can_stack.items():
                # print(stacked_key,stacked_items,cat in stacked_items,stacked_key in x[cname].keys())
                if cat in stacked_items and stacked_key in x[cname].keys():
                    # print('something')
                    tier_2_matched[cat] = stacked_key

            # print('here',tier_2_matched)

            if cat in categories_that_cant_go_others and cat in x[cname].keys():
                cat_list.append(x[cname][cat])
            elif cat in categories_that_can_stack.keys() and cat in x[cname].keys():
                cat_list.append(x[cname][cat])
                #cat_list.append(x[cname][tier_2_matched[cat]])
            elif cat == 'other':
                pass
                # cat_list.append(x[cname]['other'])
            elif cat in categories_that_cant_go_others:
                pass
            elif cat == 'ewallet':
                pass
            elif cat in x[cname].keys():
                cat_list.append(x[cname][cat])

        # print('cat_list')
        # print(cat_list)

        if cat_list and cat in categories_that_can_stack.keys():
            # print('here')
            agg_spend_by_category = sum([spend_by_category[sub_cat] for sub_cat in categories_that_can_stack[cat] if sub_cat in spend_by_category.keys()])
            prob += pulp.lpSum(cat_list) <= agg_spend_by_category, f'Cat_Spend_same_name{cat}'
        elif cat_list: 
            prob += pulp.lpSum(cat_list) <= spend_by_category[cat], f'Cat_Spend_same_name{cat}'

    # Handle specifically on 
    for cat,sub_cat in categories_that_can_stack.items():
        # print(cat,sub_cat)
        full_include_base = sub_cat + [cat]
        # print(full_include_base)
        cat_list = []
        for cname in card_names:
            cat_list += [x[cname][sub_cat] for sub_cat in full_include_base if sub_cat in x[cname].keys()]

        agg_spend_by_category = sum([spend_by_category[sub_cat] for sub_cat in categories_that_can_stack[cat] if sub_cat in spend_by_category.keys()])

        # print(cat_list)
        prob += pulp.lpSum(cat_list) <= agg_spend_by_category , f'StackableSpend_{cat}'

    # Constraint 2. All Spending should not exceed total spend of that month
    all_spendings = []
    for cdict in cards:
        cname = cdict.get('name')
        for cat in categories:
            if cat in x[cname].keys():
                all_spendings.append(x[cname][cat])

    prob+= pulp.lpSum(all_spendings) <= bigM, 'Max_spend'

    # Constraint 3: Link total x & z spendings
    # for cat in categories:
    for cdict in cards:
        cname = cdict.get('name')
        rates = cdict.get('rates')
        # print()
        # print(cname)
            
        for cat in categories:
            cat_list = []
            z_cat_list = []

            if not cat in x[cname].keys():
                continue
            rate = rates.get(cat,0)
            prob += z[cname][cat]  <= x[cname][cat] * rate , f'X_Z_link_{cname}_{cat}'

    #constraint 3: rebate_var[c][cat]≤rate[c][cat]∗spend[c][cat]
    #constraint 4: rebate_var[c][cat]≤cap[c][cat]

    # # Constraint 3. Rebate Per Card Per Category Cap must not Spend * Rate
    # for cdict in cards:
    #     cname = cdict.get('name')
    #     rates = cdict.get('rates')
    #     rebate_cap = cdict.get('rebate_caps',{}) or {}
    #     print()
    #     print(cname)

    #     for cat in categories:
    #         if not cat in x[cname].keys():
    #             continue
    #         rate = rates.get(cat)
    #         print(cat,rate)
    #         prob += z[cname][cat] <= rate * x[cname][cat] , f'RatexSpend_Cap{cname}_{cat}'
        
        # for cat, cap_val in rebate_cap.items():
        #     if cat not in z[cname].keys():
        #         continue
            # rate = rates.get(cat)
            # print(cname,cat,cap_val,rate)

            # prob += z[cname][cat] <= cap_val , f'CatCap_{cname}_{cat}'


    # Constrain 4. Rebate Per Card Per Category Cap must not exceed caps
    for cdict in cards:
        cname = cdict.get('name')
        rates = cdict.get('rates')
        rebate_cap = cdict.get('rebate_caps',{}) or {}

        for cat, cap_val in rebate_cap.items():
            if cat not in z[cname].keys():
                continue
            rate = rates.get(cat)
            # print(cname,cat,cap_val,rate)

            prob += z[cname][cat] <= cap_val , f'CatCap_{cname}_{cat}'

    # Constraint 5: rebate constraints — card earns rebate only if category minimums met 
    # Further link x and z with activate flag
    for cdict in cards:
        cname = cdict['name']
        min_spends = cdict.get('min_spend_category_for_rebate', {}) or {}
        if len(min_spends) > 0:
            for cat, min_amt in min_spends.items():
                #if cat not in act[cname].keys():
                if cat not in x[cname].keys():
                    continue
                prob += x[cname][cat] >= min_amt * act[cname][cat],  f'Activation_x_{cname}_{cat}'
                prob += z[cname][cat] <= bigM * act[cname][cat],  f'Activation_z_{cname}_{cat}'

    # Constraint 6: link y (rebate binary) with total spend on the card
    for cdict in cards:
        cname = cdict['name']
        min_spend = cdict.get('min_spend_for_rebate', None)
        if min_spend is not None and min_spend > 0:
            total_spend_on_card = []
            for cat in categories:
                if not cat in x[cname].keys():
                    continue
                total_spend_on_card += x[cname][cat]
            
            total_spend_on_card = pulp.lpSum(x[cname][cat] for cat in categories if cat in x[cname].keys())
            prob += total_spend_on_card >= min_spend * y[cname], f'rebateLowerBound_{cname}'

        # total_spend_on_card = pulp.lpSum(x[cname][cat] for cat in categories if cat in x[cname].keys())
        prob += total_spend_on_card <= bigM * y[cname], f'rebateUpperBound_{cname}'

    prob.solve(pulp.PULP_CBC_CMD(msg=1))

    # ---------------------------
    # OUTPUT RESULTS
    # ---------------------------
    print('Status:', pulp.LpStatus[prob.status])

    # Print the optimal value of the objective function
    print("\nOptimal Objective Value =", prob.objective.value())

    all_vars = []
    for cname in card_names:
        print()
        print(cname)
        for aa in categories:
            if aa in x[cname].keys():
                var = x[cname][aa].varValue
                all_vars.append(var)
                print(aa,var)

    print()
    print(sum(all_vars),sum(spend_by_category.values()))


    def summary():
        """
        Prettier Outputs
        """
        # Compute outputs
        assignment = {c: {} for c in card_names}
        card_total = {c: 0.0 for c in card_names}
        card_rebate = {c: 0.0 for c in card_names}
        
        for cname in card_names:
            for cat in categories:
                if not cat in x[cname].keys():
                    continue
                val = x[cname][cat].varValue or 0.0
                if val == 0:
                    continue
                card_total[cname] += val
                rate = next((c['rates'].get(cat, 0.0) for c in cards if c['name'] == cname), 0.0)
                # card_rebate[cname] += rate * val
                card_rebate_val = z[cname][cat].varValue or 0.0
                card_rebate[cname] += card_rebate_val
                assignment[cname][cat] = {"spend":val,"rate":rate,"Rebate RM":card_rebate_val}
        
        
        annual_fee = {}
        for cdict in cards:
            cname = cdict['name']
            yval = y[cname].varValue if y[cname].varValue is not None else 0
            annual_fee[cname] = (yval * (cdict.get('annual_fee', 0.0) or 0.0))
        
            # Minus Cash Rebate
            card_rebate[cname] -= annual_fee[cname]/12
        
        
        print('\nAssignment (amounts charged per card and category):')
        pprint(assignment)
        print('\nCard totals:')
        pprint(card_total)
        print('\nRebate from rates per card:')
        pprint(card_rebate)
        print('\nAnnual Fee per card:')
        pprint(annual_fee)
        print('\nTotal rebate: ', pulp.value(prob.objective))
        
        
        # Nicely formatted per-category summary
        print('\nPer-category allocation:')
        for cat in categories:
            print('\nCategory:', cat)
            for cname in card_names:
                if cat in assignment[cname]:
                    print(f' {cname}: {assignment[cname][cat]['spend']:.2f}')

        return assignment,card_total,card_rebate,annual_fee
    
    return summary()

    
