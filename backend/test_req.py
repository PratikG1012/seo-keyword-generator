import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from keyword_engine import generate_keywords
import json

if __name__ == "__main__":
    res = generate_keywords("fitness")
    print(json.dumps(res, indent=2))
