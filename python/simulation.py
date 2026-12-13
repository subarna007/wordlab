import math
import random
from collections import Counter, defaultdict

def load_words():
    try:
        with open("data/possible_words.txt", "r") as f:
            solutions = [w.strip().lower() for w in f if len(w.strip()) == 5]
        with open("data/allowed_words.txt", "r") as f:
            allowed = [w.strip().lower() for w in f if len(w.strip()) == 5]
        return solutions, allowed
    except FileNotFoundError:
        # Fallback for testing if files aren't there
        return ["crane", "tares", "alone", "naval"], ["crane", "tares", "alone", "naval", "candy"]

def get_pattern(guess, secret):
    pattern = [0] * 5
    secret_list = list(secret)
    guess_list = list(guess)
    for i in range(5):
        if guess_list[i] == secret_list[i]:
            pattern[i] = 2
            secret_list[i] = None
            guess_list[i] = None
    for i in range(5):
        if guess_list[i] is not None and guess_list[i] in secret_list:
            pattern[i] = 1
            secret_list[secret_list.index(guess_list[i])] = None
    return tuple(pattern)

def calculate_entropy(guess, candidates):
    if not candidates: return 0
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

def get_best_guess(candidates, allowed):
    # To keep simulation fast, if candidates are few, only search candidates
    search_pool = candidates if len(candidates) < 100 else candidates[:200] 
    best_entropy = -1
    best_guess = ""
    for w in search_pool:
        e = calculate_entropy(w, candidates)
        if e > best_entropy:
            best_entropy = e
            best_guess = w
    return best_guess

def simulate_single_game(secret, solutions, allowed):
    candidates = solutions.copy()
    for attempt in range(1, 7):
        # Use 'tares' as first guess for consistency, or random for variety
        guess = "tares" if attempt == 1 else get_best_guess(candidates, allowed)
        
        if guess == secret:
            return attempt
        
        pattern = get_pattern(guess, secret)
        candidates = [w for w in candidates if get_pattern(guess, w) == pattern]
        
        if not candidates: return None
    return None

def run_bulk_simulation(num_games=50):
    solutions, allowed = load_words()
    print(f"Starting simulation of {num_games} games...")
    
    results = []
    for i in range(num_games):
        secret = random.choice(solutions)
        score = simulate_single_game(secret, solutions, allowed)
        results.append(score)
        print(f"Game {i+1}/{num_games}: Secret '{secret}' solved in {score} guesses.")

    # Stats
    wins = [r for r in results if r is not None]
    avg = sum(wins) / len(wins) if wins else 0
    dist = Counter(wins)
    
    print(f"\n--- Simulation Results ---")
    print(f"Games Played: {num_games}")
    print(f"Win Rate: {(len(wins)/num_games)*100:.1f}%")
    print(f"Average Guesses: {avg:.2f}")
    print(f"Distribution: {dict(sorted(dist.items()))}")

def solve():
    # ... (Your existing interactive solve function code here) ...
    pass

if __name__ == "__main__":
    # Change this to solve() if you want to play manually
    run_bulk_simulation(20)