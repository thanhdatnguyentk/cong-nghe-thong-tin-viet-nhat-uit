import string
import random
from collections import Counter

# Standard English Letter Frequencies
ENGLISH_FREQ = {
    'E': 12.70, 'T': 9.06, 'A': 8.17, 'O': 7.51, 'I': 6.97, 'N': 6.75,
    'S': 6.33, 'H': 6.09, 'R': 5.99, 'D': 4.25, 'L': 4.03, 'C': 2.78,
    'U': 2.76, 'M': 2.41, 'W': 2.36, 'F': 2.23, 'G': 2.02, 'Y': 1.97,
    'P': 1.93, 'B': 1.29, 'V': 0.98, 'K': 0.77, 'J': 0.15, 'X': 0.15,
    'Q': 0.10, 'Z': 0.07
}

# Common English Bigrams
ENGLISH_BIGRAMS = {
    'TH': 3.56, 'HE': 3.07, 'IN': 2.43, 'ER': 2.05, 'AN': 1.99, 'RE': 1.85,
    'ON': 1.76, 'AT': 1.49, 'EN': 1.45, 'ND': 1.35, 'TI': 1.34, 'ES': 1.34,
    'OR': 1.28, 'TE': 1.20, 'OF': 1.17, 'ED': 1.17, 'IS': 1.13, 'IT': 1.12,
    'AL': 1.09, 'AR': 1.07, 'ST': 1.05, 'TO': 1.04, 'NT': 1.04, 'NG': 0.95,
    'SE': 0.93, 'HA': 0.93, 'AS': 0.87, 'OU': 0.87, 'IO': 0.83, 'LE': 0.83,
    'VE': 0.83, 'CO': 0.79, 'ME': 0.79, 'DE': 0.76, 'HI': 0.76, 'RI': 0.73,
    'RO': 0.73, 'IC': 0.70, 'NE': 0.69, 'EA': 0.69, 'RA': 0.69, 'CE': 0.65
}

# Common Trigrams
ENGLISH_TRIGRAMS = {
    'THE': 1.81, 'AND': 0.73, 'ING': 0.72, 'ENT': 0.42, 'ION': 0.42,
    'HER': 0.36, 'FOR': 0.34, 'THA': 0.33, 'NTH': 0.33, 'INT': 0.32,
    'ERE': 0.31, 'TIO': 0.31, 'TER': 0.30, 'EST': 0.28, 'ERS': 0.28,
    'ATI': 0.26, 'HAT': 0.26, 'ATE': 0.25, 'ALL': 0.25, 'ETH': 0.24,
    'HES': 0.23, 'VER': 0.23, 'HIS': 0.23, 'OFT': 0.22, 'ITH': 0.21,
    'FTH': 0.21, 'STH': 0.21, 'OTH': 0.21, 'RES': 0.21, 'ONT': 0.20
}

def decrypt(text, mapping):
    return "".join(mapping.get(c, c) for c in text)

def score_text(text):
    """Calculate score based on Bigram and Trigram frequencies."""
    score = 0
    text_upper = text.upper()
    for i in range(len(text_upper) - 1):
        if text_upper[i:i+2] in ENGLISH_BIGRAMS:
            score += ENGLISH_BIGRAMS[text_upper[i:i+2]]
    for i in range(len(text_upper) - 2):
        if text_upper[i:i+3] in ENGLISH_TRIGRAMS:
            score += ENGLISH_TRIGRAMS[text_upper[i:i+3]] * 2
    return score

def get_initial_mapping_with_hints(ciphertext, hints):
    """
    Creates an initial mapping respecting the provided hints.
    Remaining letters are mapped based on frequency.
    """
    ciphertext = ciphertext.lower()
    letter_counts = Counter(c for c in ciphertext if c in string.ascii_lowercase)
    
    # All lowercase letters
    all_chars = list(string.ascii_lowercase)
    
    # Identify which cipher chars and plain chars are already used in hints
    used_cipher = set(hints.keys())
    used_plain = set(hints.values())
    
    # Remaining cipher chars sorted by frequency
    remaining_cipher = [item[0] for item in letter_counts.most_common() if item[0] not in used_cipher]
    # Add any missing cipher chars that weren't in the text but also not in hints
    for c in all_chars:
        if c not in used_cipher and c not in remaining_cipher:
            remaining_cipher.append(c)
            
    # Remaining plain chars sorted by English frequency
    sorted_english = sorted(ENGLISH_FREQ, key=ENGLISH_FREQ.get, reverse=True)
    remaining_plain = [c.lower() for c in sorted_english if c.lower() not in used_plain]
    
    # Create mapping
    mapping = hints.copy()
    for c, p in zip(remaining_cipher, remaining_plain):
        mapping[c] = p
        
    return mapping

def refine_mapping_constrained(ciphertext, initial_mapping, locked_cipher_keys, iterations=5000):
    """
    Hill-climbing algorithm to refine the mapping, 
    but ONLY swapping keys that are NOT in locked_cipher_keys.
    """
    current_mapping = initial_mapping.copy()
    current_text = decrypt(ciphertext, current_mapping)
    current_score = score_text(current_text)
    
    all_keys = list(current_mapping.keys())
    mutable_keys = [k for k in all_keys if k not in locked_cipher_keys]
    
    if len(mutable_keys) < 2:
        return current_mapping
    
    for i in range(iterations):
        k1, k2 = random.sample(mutable_keys, 2)
        new_mapping = current_mapping.copy()
        new_mapping[k1], new_mapping[k2] = new_mapping[k2], new_mapping[k1]
        
        new_text = decrypt(ciphertext, new_mapping)
        new_score = score_text(new_text)
        
        if new_score > current_score:
            current_score = new_score
            current_mapping = new_mapping
            
    return current_mapping

def solve_with_hints(ciphertext, hints=None):
    """
    Solves the substitution cipher using N-gram analysis, 
    respecting a dictionary of user-provided hints.
    
    Args:
        ciphertext (str): The text to decode.
        hints (dict): A dictionary mapping cipher-char to plain-char (e.g., {'x': 'a'}).
                      These mappings will be locked.
    """
    if hints is None:
        hints = {}
        
    # Normalize hints to lowercase
    hints = {k.lower(): v.lower() for k, v in hints.items()}
    
    # Initial mapping respecting hints
    initial_map = get_initial_mapping_with_hints(ciphertext, hints)
    
    # Lock the keys provided in hints
    locked_keys = list(hints.keys())
    
    print(f"Locked Keys (Hints): {locked_keys}")
    
    best_map = initial_map
    best_score = score_text(decrypt(ciphertext, initial_map))
    
    # Run optimization multiple times
    for _ in range(5): 
        refined_map = refine_mapping_constrained(ciphertext, initial_map, locked_keys, iterations=5000)
        refined_text = decrypt(ciphertext, refined_map)
        refined_score = score_text(refined_text)
        
        if refined_score > best_score:
            best_score = refined_score
            best_map = refined_map
            
    return decrypt(ciphertext, best_map)

if __name__ == "__main__":
    with open('input.txt', 'r') as f:
        content = f.read()
    
    # Example usage:
    # Let's say we know 'n' is 'e' and 'y' is 't' from previous runs or manual inspection
    user_hints = {'n': 'e', 'y': 't', 't':'h', 'x': 'o', 'q': 's', 'a': 'c'} 
    
    decoded = solve_with_hints(content, user_hints)
    print("\nDecoded Text with Hints:\n")
    print(decoded)
