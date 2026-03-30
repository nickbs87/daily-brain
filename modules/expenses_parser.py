

def parse_expense_message(text):
    
    parts = text.strip().split()
    
    if len(parts) < 2:
        raise ValueError( "Invalid format. \nExample:\n12 Καθημερινά Καφές")
    
    #amount
    amount_str = parts[0]
    
    try:
        amount = float(amount_str.replace(",", "."))
    except ValueError:
        raise ValueError("invalid amount.\nExample:\n12 Καθημερινά Καφές")
    
    #category
    category = parts[1]
    
    #merchant
    merchant = parts[2] if len(parts) > 2 else ""
    
    #note (μπορεί να έχει πολλές λέξεις)
    note = " ".join(parts[3:]) if len(parts) > 3 else ""
    
    return amount, category, merchant, note

    