import re
 
def contains_profanity(text: str) -> bool:
    profanity_pattern = re.compile(r'\b(?:badword1|badword2|badword3)\b', re.IGNORECASE)
    return bool(profanity_pattern.search(text))

def find_matches(text: str, pattern: str) -> list:
    return re.findall(pattern, text)