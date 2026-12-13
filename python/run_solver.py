import math
from collections import Counter, defaultdict

def load_words():
    # Using the filenames found in your 'data' folder
    with open("data/possible_words.txt", "r") as f:
        solutions = [w.strip().lower() for w in f if len(w.strip()) == 5]
    with open("data/allowed_words.txt", "r") as f:
        allowed = [w.strip().lower() for w in f if len(w.strip()) == 5]
    return solutions, allowed

def get_pattern(guess, secret):
    """Calculates the Wordle green/yellow/gray pattern."""
    pattern = [0] * 5
    secret_list = list(secret)
    guess_list = list(guess)
    
    # First pass: Greens
    for i in range(5):
        if guess_list[i] == secret_list[i]:
            pattern[i] = 2
            secret_list[i] = None
            guess_list[i] = None
            
    # Second pass: Yellows
    for i in range(5):
        if guess_list[i] is not None and guess_list[i] in secret_list:
            pattern[i] = 1
            secret_list[secret_list.index(guess_list[i])] = None
            
    return tuple(pattern)

def calculate_entropy(guess, candidates):
    """H = sum( p * log2(1/p) )"""
    counts = defaultdict(int)
    for word in candidates:
        pattern = get_pattern(guess, word)
        counts[pattern] += 1
    
    entropy = 0
    total = len(candidates)
    for count in counts.values():
        p = count / total
        entropy += p * math.log2(1/p)
    return entropy

def solve():
    solutions, allowed = load_words()
    candidates = solutions
    
    print(f"--- Wordle Entropy Solver ---")
    print(f"Loaded {len(solutions)} possible solutions.")
    
    for i in range(1, 7):
        if i == 1:
            # 'tares' is one of the mathematically optimal openers from the video
            guess = "tares" 
        else:
            print(f"Scanning {len(candidates)} words to find max entropy...")
            # To keep it fast, we search within the remaining candidates
            # In the full version, you'd search all 12,000+ allowed words
            best_entropy = -1
            guess = ""
            for w in candidates:
                e = calculate_entropy(w, candidates)
                if e > best_entropy:
                    best_entropy = e
                    guess = w
            
        entropy = calculate_entropy(guess, candidates)
        print(f"\nATTEMPT {i}")
        print(f"Recommended Guess: {guess.upper()}")
        print(f"Expected Information Gain: {entropy:.2f} bits")
        
        feedback_str = input("Enter feedback (g=green, y=yellow, b=black/gray) e.g. 'gybbg': ").lower()
        
        if feedback_str == "ggggg":
            print(f"WINNER! Solved in {i} guesses.")
            break
            
        feedback = tuple({'b': 0, 'y': 1, 'g': 2}[c] for c in feedback_str)
        
        # Filter the list
        candidates = [w for w in candidates if get_pattern(guess, w) == feedback]
        
        print(f"Remaining possibilities: {len(candidates)}")
        if len(candidates) <= 8:
            print(f"Possible words: {', '.join(candidates)}")
        if not candidates:
            print("No words match that feedback. Check your input!")
            break

if __name__ == "__main__":
    solve()