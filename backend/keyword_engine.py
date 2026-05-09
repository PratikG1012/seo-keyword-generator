import requests
import json
import re

def classify_intent(keyword):
    # Basic intent classifier based on keyword modifiers
    keyword_lower = keyword.lower()
    
    informational_modifiers = ['how', 'what', 'why', 'when', 'where', 'who', 'guide', 'tutorial', 'tips', 'ideas', 'examples', 'learn']
    transactional_modifiers = ['buy', 'cheap', 'price', 'pricing', 'discount', 'coupon', 'order', 'purchase', 'hire']
    commercial_modifiers = ['best', 'top', 'review', 'vs', 'versus', 'compare', 'comparison', 'software', 'tool', 'service']
    navigational_modifiers = ['login', 'signin', 'sign up', 'contact', 'support']
    
    if any(re.search(r'\b' + mod + r'\b', keyword_lower) for mod in transactional_modifiers):
        return "Transactional"
    if any(re.search(r'\b' + mod + r'\b', keyword_lower) for mod in commercial_modifiers):
        return "Commercial"
    if any(re.search(r'\b' + mod + r'\b', keyword_lower) for mod in informational_modifiers):
        return "Informational"
    if any(re.search(r'\b' + mod + r'\b', keyword_lower) for mod in navigational_modifiers):
        return "Navigational"
        
    return "Informational" # Default fallback

def fetch_google_autocomplete(query):
    try:
        url = f"http://suggestqueries.google.com/complete/search?client=chrome&q={query}"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = json.loads(response.text)
            return data[1] if len(data) > 1 else []
    except Exception as e:
        print(f"Error fetching {query}: {e}")
    return []

def extract_cluster(keyword, seed):
    # Extract the main topic modifier for clustering
    seed_parts = set(seed.lower().split())
    kw_parts = keyword.lower().split()
    
    diff = [w for w in kw_parts if w not in seed_parts]
    
    stop_words = {'for', 'and', 'the', 'to', 'in', 'of', 'with', 'a', 'how', 'best', 'is', 'on', 'what', 'are', 'at'}
    for word in diff:
        if word not in stop_words and len(word) > 2:
            return word.capitalize()
            
    return "General"

def generate_keywords(seed_keyword):
    all_keywords = set()
    
    # 1. Base query
    base_results = fetch_google_autocomplete(seed_keyword)
    all_keywords.update(base_results)
    
    # 2. Mini Alphabet Soup (keep it snappy)
    modifiers = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'for', 'with', 'vs']
    for mod in modifiers:
        query = f"{seed_keyword} {mod}"
        results = fetch_google_autocomplete(query)
        all_keywords.update(results)
        
    final_results = []
    
    for kw in all_keywords:
        if kw.lower() == seed_keyword.lower():
            continue
            
        intent = classify_intent(kw)
        cluster = extract_cluster(kw, seed_keyword)
        
        # Synthetic mock metrics
        words_count = len(kw.split())
        base_vol = 100000 / (words_count ** 2)
        volume = int(base_vol) - (int(base_vol) % 10) 
        if volume < 10: volume = 10
        
        # KD is based loosely on intent + length
        kd = 20 + (5 - words_count) * 10
        if intent == "Commercial": kd += 25
        elif intent == "Transactional": kd += 35
        
        # Clamp values
        if kd > 99: kd = 99
        if kd < 1: kd = 1
        kd = int(kd)
        
        final_results.append({
            "keyword": kw,
            "intent": intent,
            "cluster": cluster,
            "volume": volume,
            "kd": kd
        })
        
    final_results = sorted(final_results, key=lambda x: x['volume'], reverse=True)
    return final_results