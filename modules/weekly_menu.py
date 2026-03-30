from modules.config import GEMINI_API_KEY
from google import genai

from datetime import datetime
from modules.config import WEEKLY_MENU_DIR
from pathlib import Path
import markdown
from weasyprint import HTML



def get_weekly_menu_plan():
    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt= """
    Θέλω να δημιουργήσεις εβδομαδιαίο μενού για οικογένεια 4 ατόμων 
    (2 ενήλικες και 2 παιδιά δημοτικού ηλικίας 8–10 ετών).

    Στόχος ημερήσιας ενέργειας για τα παιδιά: 1500–1700 kcal.

    Το μενού πρέπει να περιλαμβάνει για κάθε ημέρα:
    - πρωινό για σχολείο
    - μεσημεριανό για σχολείο
    - βραδινό για όλη την οικογένεια

    Τα γεύματα σχολείου πρέπει:
    - να τρώγονται κρύα
    - να μεταφέρονται εύκολα σε lunchbox
    - να διατηρούνται εκτός ψυγείου μέχρι το μεσημέρι
    - να είναι απλά και πρακτικά για παιδιά

    Οι συνταγές να είναι:
    - οικονομικές
    - εύκολες
    - καθημερινές
    - με υλικά που βρίσκονται εύκολα σε ελληνικό σούπερ μάρκετ
    - χρόνος μαγειρέματος έως 50 λεπτά

    Διατροφικοί κανόνες:

    - Να υπάρχει εναλλαγή πρωτεϊνών μέσα στην εβδομάδα
    (κοτόπουλο, αυγό, τόνος, όσπρια, κιμάς, τυρί, ψάρι κλπ).
    - Να μην επαναλαμβάνεται η ίδια βασική πρωτεΐνη σε συνεχόμενες ημέρες.
    - Να υπάρχει εναλλαγή υδατανθράκων
    (ρύζι, πατάτα, μακαρόνια, ψωμί, πλιγούρι, κριθαράκι κλπ).
    - Να χρησιμοποιούνται όσο γίνεται υλικά εποχής.
    - Να αποφεύγονται gourmet ή περίπλοκες συνταγές.
    - Να υπάρχει επαναχρησιμοποίηση υλικών μέσα στην εβδομάδα για οικονομία.

    Για κάθε γεύμα θέλω:

    1. Τίτλο συνταγής
    2. Χρόνο μαγειρέματος
    3. Υλικά σε γραμμάρια (για οικογένεια 4 ατόμων)
    4. Σύντομα βήματα εκτέλεσης
    5. Ποσότητα παιδικής μερίδας σε γραμμάρια
    6. Θερμίδες ανά παιδική μερίδα

    Μετά το εβδομαδιαίο μενού δημιούργησε:

    1. Συνολική λίστα αγορών για όλη την εβδομάδα
    2. Ομαδοποίηση υλικών σε κατηγορίες:

    - λαχανικά
    - φρούτα
    - κρέας / ψάρι
    - γαλακτοκομικά
    - ξηρά τρόφιμα
    - λοιπά

    Η απάντηση να είναι σε καθαρή δομή markdown.

    Η δομή για κάθε ημέρα να είναι:

    # Δευτέρα

    ## Πρωινό σχολείου
    ...

    ## Μεσημεριανό σχολείου
    ...

    ## Βραδινό
    ...

    Επανάλαβε για 7 ημέρες.

    Στο τέλος πρόσθεσε:

    # Συνολική λίστα αγορών εβδομάδας
    ...    
    """
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents= prompt
    )
        
    return(response.text)
    
    

def save_weekly_menu_md(menu_text):
    WEEKLY_MENU_DIR.mkdir(exist_ok=True)
    
    today_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"weekly_menu_{today_str}.md"
    file_path = WEEKLY_MENU_DIR / filename
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(menu_text)

    return file_path



def save_weekly_menu_pdf(md_path):
    pdf_path = md_path.with_suffix(".pdf")
    
    with open(md_path, "r", encoding="utf-8") as f:
        md_text = f.read()
    html = markdown.markdown(md_text)
    HTML(string=html).write_pdf(pdf_path)       
    return pdf_path

    
if __name__ == "__main__":
    menu_text = get_weekly_menu_plan()
    md_path = save_weekly_menu_md(menu_text)
    pdf_path = save_weekly_menu_pdf(md_path)
    
    print("Saved markdown", md_path)
    print("Saved pdf:", pdf_path)
