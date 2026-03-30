from modules.budget import load_budgets
from modules.config import BUDGETS_PATH




def get_valid_categories():
    budgets = load_budgets(BUDGETS_PATH)
    return set(budgets.keys())



def validate_category(category):
    valid_categories = get_valid_categories()
    return category in valid_categories
    

