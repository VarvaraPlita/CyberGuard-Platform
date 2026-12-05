import subprocess
import json

def analyze_threat(description: str) -> str:
    """
    Αναλύει μια πιθανή κυβερνοαπειλή χρησιμοποιώντας Llama2 μέσω τοπικού LLM backend (π.χ. Ollama).
    
    Args:
        description (str): Η περιγραφή ή το ύποπτο περιεχόμενο από τον χρήστη.

    Returns:
        str: Ανάλυση του LLM που εξηγεί τι είναι η απειλή και τι ενέργειες πρέπει να ληφθούν.
    """
    prompt = (
        "Είσαι ένας έμπειρος αναλυτής κυβερνοασφάλειας. "
        "Ο χρήστης σου δίνει ύποπτο περιεχόμενο που μπορεί να είναι κακόβουλο email, σύνδεσμος, URL, αρχείο ή οποιαδήποτε άλλη απάτη. "
        "Πρέπει να του απαντήσεις με:\n\n"
        "- Αν πρόκειται για κυβερνοαπειλή και τι τύπου είναι (π.χ. phishing, scam, malware, spoofing, credential harvesting κλπ)\n"
        "- Τι ακριβώς δείχνει ότι είναι απάτη\n"
        "- Τι πρέπει να κάνει: π.χ. να αγνοήσει, να το αναφέρει στην εταιρεία, να αλλάξει κωδικό, να μην πατήσει το link κλπ\n\n"
        "Περιεχόμενο προς ανάλυση:\n"
        f"{description.strip()}"
    )

    try:
        result = subprocess.run(
            ["ollama", "run", "llama2", prompt],
            capture_output=True,
            text=True,
            timeout=600
        )
        if result.returncode != 0:
            return "⚠️ Σφάλμα κατά την εκτέλεση του μοντέλου. Βεβαιώσου ότι το Ollama και το μοντέλο llama2 λειτουργούν σωστά."

        return result.stdout.strip()
    except subprocess.TimeoutExpired:
        return "⚠️ Το μοντέλο καθυστέρησε υπερβολικά να απαντήσει. Δοκίμασε ξανά ή έλεγξε την εγκατάσταση του Ollama."
    except Exception as e:
        return f"⚠️ Σφάλμα κατά την ανάλυση της απειλής: {str(e)}"
