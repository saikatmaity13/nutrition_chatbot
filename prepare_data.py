import pandas as pd

# Define categories that are not vegan to filter the dataset
NON_VEGAN_CATEGORIES = ['Meat', 'Dairy', 'Seafood'] 

def load_and_prepare_data(filepath='daily_food_nutrition_dataset.csv', diet_type='non-vegan'):
    """
    Loads the dataset and filters it based on dietary preference (vegan/non-vegan).
    """
    try:
        df = pd.read_csv(filepath)
    except FileNotFoundError:
        print(f"Error: The file {filepath} was not found.")
        return None, None, None, None

    df_foods = df.drop_duplicates(subset='Food_Item').reset_index(drop=True)

    # Filter based on diet type
    if diet_type == 'vegan':
        # Exclude all food items from non-vegan categories
        df_foods = df_foods[~df_foods['Category'].isin(NON_VEGAN_CATEGORIES)]
        print(f"Filtering for VEGAN diet. Found {len(df_foods)} vegan food items.")
    else:
        print(f"Filtering for NON-VEGAN diet. Found {len(df_foods)} food items.")


    # Create separate dataframes for each meal type from the filtered list
    breakfast_options = df_foods[df_foods['Meal_Type'] == 'Breakfast'].copy()
    lunch_options = df_foods[df_foods['Meal_Type'] == 'Lunch'].copy()
    dinner_options = df_foods[df_foods['Meal_Type'] == 'Dinner'].copy()
    snack_options = df_foods[df_foods['Meal_Type'] == 'Snack'].copy()

    return breakfast_options, lunch_options, dinner_options, snack_options
