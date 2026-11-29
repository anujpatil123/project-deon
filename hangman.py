import random

# A small built-in English word list. Add more words whenever you like.
WORDS = [
    "PYTHON", "HANGMAN", "COMPUTER", "PROGRAM", "DEVELOPER",
    "KEYBOARD", "MONITOR", "SOFTWARE", "ALGORITHM", "VARIABLE",
    "FUNCTION", "DATABASE", "NETWORK", "SCIENCE", "CHALLENGE",
]

# Six incorrect guesses are allowed. The stages show the hangman
# being drawn after each mistake.
HANGMAN_STAGES = [
    r"""
     +---+
     |   |
         |
         |
         |
         |
    =========
""",
    r"""
     +---+
     |   |
     O   |
         |
         |
         |
    =========
""",
    r"""
     +---+
     |   |
     O   |
     |   |
         |
         |
    =========
""",
    r"""
     +---+
     |   |
     O   |
    /|   |
         |
         |
    =========
""",
    r"""
     +---+
     |   |
     O   |
    /|\  |
         |
         |
    =========
""",
    r"""
     +---+
     |   |
     O   |
    /|\  |
    /    |
         |
    =========
""",
    r"""
     +---+
     |   |
     O   |
    /|\  |
    / \  |
         |
    =========
""",
]


def display_word(secret_word, guessed_letters):
    """Return the word with unguessed letters replaced by underscores."""
    return " ".join(
        letter if letter in guessed_letters else "_"
        for letter in secret_word
    )


def play_hangman():
    secret_word = random.choice(WORDS)
    guessed_letters = set()
    incorrect_guesses = 0
    max_mistakes = 6

    print("Welcome to Hangman!")
    print("Guess the secret English word one letter at a time.")
    print(f"You can make up to {max_mistakes} incorrect guesses.")

    while incorrect_guesses < max_mistakes:
        print("\n" + HANGMAN_STAGES[incorrect_guesses])
        print("Word:", display_word(secret_word, guessed_letters))
        print(f"Incorrect guesses: {incorrect_guesses}/{max_mistakes}")

        guess = input("Enter one letter: ").strip().upper()

        if len(guess) != 1 or not guess.isalpha():
            print("Please enter exactly one letter (A-Z).")
            continue

        if guess in guessed_letters:
            print("You already guessed that letter. Try another one.")
            continue

        guessed_letters.add(guess)

        if guess in secret_word:
            print("Correct guess!")
            if all(letter in guessed_letters for letter in secret_word):
                print("\n" + HANGMAN_STAGES[incorrect_guesses])
                print("Word:", display_word(secret_word, guessed_letters))
                print(f"Congratulations! You guessed {secret_word}!")
                return
        else:
            incorrect_guesses += 1
            print("Incorrect guess!")

    print("\n" + HANGMAN_STAGES[max_mistakes])
    print(f"Game over! The secret word was: {secret_word}")


if __name__ == "__main__":
    play_hangman()
