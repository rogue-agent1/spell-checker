#!/usr/bin/env python3
"""spell_check - Spell checker with edit distance."""
import sys, argparse, json, re

COMMON = set("the be to of and a in that have i it for not on with he as you do at this but his by from they we say her she or an will my one all would there their what so up out if about who get which go me when make can like time no just him know take people into year your good some could them see other than then now look only come its over think also back after use two how our work first well way even new want because any these give day most us".split())

def levenshtein(a, b):
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a):
        curr = [i + 1]
        for j, cb in enumerate(b):
            curr.append(min(prev[j] + (ca != cb), prev[j+1] + 1, curr[j] + 1))
        prev = curr
    return prev[-1]

def suggest(word, dictionary, max_dist=2, limit=5):
    word = word.lower()
    candidates = []
    for w in dictionary:
        d = levenshtein(word, w)
        if d <= max_dist and d > 0:
            candidates.append((d, w))
    candidates.sort()
    return [w for _, w in candidates[:limit]]

def main():
    p = argparse.ArgumentParser(description="Spell checker")
    p.add_argument("text", help="Text to check or @filename")
    p.add_argument("--dict", help="Dictionary file (one word per line)")
    args = p.parse_args()
    text = args.text
    if text.startswith("@"):
        with open(text[1:]) as f: text = f.read()
    if args.dict:
        with open(args.dict) as f: dictionary = set(f.read().split())
    else:
        dictionary = COMMON
    words = re.findall(r"[a-zA-Z]+", text)
    misspelled = []
    for w in words:
        if w.lower() not in dictionary and len(w) > 1:
            suggestions = suggest(w, dictionary)
            misspelled.append({"word": w, "suggestions": suggestions})
    print(json.dumps({"total_words": len(words), "misspelled": len(misspelled), "errors": misspelled[:20]}, indent=2))

if __name__ == "__main__": main()
