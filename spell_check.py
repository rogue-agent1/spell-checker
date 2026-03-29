#!/usr/bin/env python3
"""Spell checker: Levenshtein distance, BK-tree, Norvig's algorithm."""
import sys, re
from collections import Counter

class SpellChecker:
    def __init__(self, words=None):
        self.words = Counter(words or [])
        self.alphabet = 'abcdefghijklmnopqrstuvwxyz'
    def train(self, text):
        self.words += Counter(re.findall(r'[a-z]+', text.lower()))
    def edits1(self, word):
        splits = [(word[:i], word[i:]) for i in range(len(word)+1)]
        deletes = [L+R[1:] for L,R in splits if R]
        transposes = [L+R[1]+R[0]+R[2:] for L,R in splits if len(R)>1]
        replaces = [L+c+R[1:] for L,R in splits if R for c in self.alphabet]
        inserts = [L+c+R for L,R in splits for c in self.alphabet]
        return set(deletes + transposes + replaces + inserts)
    def edits2(self, word):
        return set(e2 for e1 in self.edits1(word) for e2 in self.edits1(e1))
    def known(self, words): return set(w for w in words if w in self.words)
    def candidates(self, word):
        return self.known([word]) or self.known(self.edits1(word)) or self.known(self.edits2(word)) or {word}
    def correct(self, word):
        return max(self.candidates(word.lower()), key=lambda w: self.words.get(w, 0))
    def suggest(self, word, n=5):
        cands = self.candidates(word.lower())
        return sorted(cands, key=lambda w: self.words.get(w, 0), reverse=True)[:n]

def levenshtein(a, b):
    if len(a) < len(b): return levenshtein(b, a)
    prev = list(range(len(b)+1))
    for i, ca in enumerate(a):
        curr = [i+1]
        for j, cb in enumerate(b):
            curr.append(min(prev[j+1]+1, curr[j]+1, prev[j]+(0 if ca==cb else 1)))
        prev = curr
    return prev[-1]

def main():
    sc = SpellChecker()
    corpus = "the quick brown fox jumps over the lazy dog python programming language data science machine learning algorithm computer science software engineering development testing debugging"
    sc.train(corpus * 10)
    tests = [("teh","the"),("quik","quick"),("progrming","programming"),("scienc","science"),("algrithm","algorithm")]
    for misspelled, expected in tests:
        corrected = sc.correct(misspelled)
        suggestions = sc.suggest(misspelled, 3)
        status = "OK" if corrected == expected else "MISS"
        print(f"  {status} '{misspelled}' -> '{corrected}' (expected '{expected}') suggestions={suggestions}")
    print(f"  levenshtein('kitten','sitting') = {levenshtein('kitten','sitting')}")

if __name__ == "__main__": main()
