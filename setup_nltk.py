"""
setup_nltk.py
-------------
Run this once after installing dependencies to download the NLTK data
packages used for tokenization-related utilities in the project.

Usage:
    python setup_nltk.py
"""

import nltk

REQUIRED_PACKAGES = ["punkt", "punkt_tab", "stopwords", "vader_lexicon"]

if __name__ == "__main__":
    for pkg in REQUIRED_PACKAGES:
        try:
            nltk.download(pkg)
        except Exception as e:
            print(f"Could not download '{pkg}': {e}")
    print("NLTK setup complete.")
