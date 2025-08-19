from datetime import datetime
import pandas as pd

NON_VEGAN_CATEGORIES = ['Meat', 'Dairy', 'Seafood'] 

def generate_diet_plan(target_calories, breakfast_df, lunch_df, dinner_df, snack_df, diet_type='non-vegan'):
    """
    Generates a full-day diet plan that is aware of the current time.
    """
    targets = {
        "Breakfast": target_calories * 0.25,
        "Lunch": target_calories * 0.35,
        "Dinner": target_calories * 0.30,
        "Snack": target_calories * 0.10
    }
    meal_options = {"Breakfast": breakfast_df, "Lunch": lunch_df, "Dinner": dinner_df, "Snack": snack_df}
    diet_plan = {}
    total_calories = 0
    
    # --- Time-Aware Meal Prioritization ---
    current_hour = datetime.now().hour
    priority_meal = None
    if 5 <= current_hour < 11:
        priority_meal = "Breakfast"
    elif 11 <= current_hour < 16:
        priority_meal = "Lunch"
    elif 16 <= current_hour < 22:
        priority_meal = "Dinner"

    # 1. Select the priority meal first if applicable
    if priority_meal:
        # Special logic for non-vegan to ensure a non-vegan item is chosen if possible
        if diet_type == 'non-vegan' and priority_meal in ["Lunch", "Dinner"]:
            non_vegan_options = meal_options[priority_meal][meal_options[priority_meal]['Category'].isin(NON_VEGAN_CATEGORIES)]
            if not non_vegan_options.empty:
                options = non_vegan_options
            else:
                options = meal_options[priority_meal]
        else:
            options = meal_options[priority_meal]

        if not options.empty:
            best_match_index = (options['Calories (kcal)'] - targets[priority_meal]).abs().idxmin()
            best_food = options.loc[best_match_index]
            diet_plan[priority_meal] = best_food.to_dict()
            total_calories += best_food['Calories (kcal)']

    # 2. Iterate through all meals to fill in the rest of the plan
    for meal, meal_target_calories in targets.items():
        if meal in diet_plan: # Skip if already selected
            continue

        options = meal_options[meal]
        if options.empty:
            diet_plan[meal] = None
            continue
        
        # Ensure a non-vegan item is selected for lunch/dinner if not already done
        if diet_type == 'non-vegan' and meal in ["Lunch", "Dinner"] and "Lunch" not in diet_plan and "Dinner" not in diet_plan:
             non_vegan_options = options[options['Category'].isin(NON_VEGAN_CATEGORIES)]
             if not non_vegan_options.empty:
                 options = non_vegan_options

        best_match_index = (options['Calories (kcal)'] - meal_target_calories).abs().idxmin()
        best_food = options.loc[best_match_index]
        diet_plan[meal] = best_food.to_dict()
        total_calories += best_food['Calories (kcal)']

    diet_plan['Total_Estimated_Calories'] = total_calories
    return diet_plan


def swap_meal(meal_to_swap, current_plan, breakfast_df, lunch_df, dinner_df, snack_df):
    """
    Swaps a single meal in the current diet plan for the next best option.
    """
    meal_options = {"Breakfast": breakfast_df, "Lunch": lunch_df, "Dinner": dinner_df, "Snack": snack_df}
    
    options_df = meal_options[meal_to_swap]
    current_food_item = current_plan[meal_to_swap]['Food_Item']
    
    available_options = options_df[options_df['Food_Item'] != current_food_item]
    
    if available_options.empty:
        return current_plan # No other options available to swap

    original_total_calories = sum(details['Calories (kcal)'] for meal, details in current_plan.items() if isinstance(details, dict))
    target_calories_for_meal = {
        "Breakfast": original_total_calories * 0.25,
        "Lunch": original_total_calories * 0.35,
        "Dinner": original_total_calories * 0.30,
        "Snack": original_total_calories * 0.10
    }[meal_to_swap]

    best_match_index = (available_options['Calories (kcal)'] - target_calories_for_meal).abs().idxmin()
    new_food = available_options.loc[best_match_index]
    
    current_plan[meal_to_swap] = new_food.to_dict()
    
    new_total_calories = sum(details['Calories (kcal)'] for meal, details in current_plan.items() if isinstance(details, dict))
    current_plan['Total_Estimated_Calories'] = new_total_calories
    
    return current_plan