#!/usr/bin/env python3
"""Spell checker — Levenshtein distance with suggestions."""
import sys, re
from collections import Counter

def edit_distance(a, b):
    m, n = len(a), len(b)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0] = i
    for j in range(n+1): dp[0][j] = j
    for i in range(1, m+1):
        for j in range(1, n+1):
            if a[i-1] == b[j-1]: dp[i][j] = dp[i-1][j-1]
            else: dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
    return dp[m][n]

class SpellChecker:
    def __init__(self):
        self.words = Counter()
    def train(self, text):
        self.words.update(re.findall(r'[a-z]+', text.lower()))
    def known(self, words): return {w for w in words if w in self.words}
    def edits1(self, word):
        letters = 'abcdefghijklmnopqrstuvwxyz'; splits = [(word[:i], word[i:]) for i in range(len(word)+1)]
        deletes = [L + R[1:] for L, R in splits if R]
        transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R) > 1]
        replaces = [L + c + R[1:] for L, R in splits if R for c in letters]
        inserts = [L + c + R for L, R in splits for c in letters]
        return set(deletes + transposes + replaces + inserts)
    def candidates(self, word):
        return self.known([word]) or self.known(self.edits1(word)) or {word}
    def correct(self, word):
        return max(self.candidates(word.lower()), key=lambda w: self.words.get(w, 0))
    def suggest(self, word, n=5):
        cands = self.candidates(word.lower())
        return sorted(cands, key=lambda w: (-self.words.get(w, 0), edit_distance(word, w)))[:n]

if __name__ == "__main__":
    sc = SpellChecker()
    corpus = "the quick brown fox jumps over the lazy dog the fox is quick and brown the dog is lazy and slow"
    sc.train(corpus * 100)
    sc.train("python programming language code function class method variable string integer")
    tests = ["teh", "quik", "brwn", "foxx", "pythn", "programing"]
    for word in tests:
        corrected = sc.correct(word)
        suggestions = sc.suggest(word, 3)
        print(f"  '{word}' -> '{corrected}' (suggestions: {suggestions})")
