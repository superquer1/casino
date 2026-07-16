#!/usr/bin/env python3
"""
Terminál Kaszinó
================
Egy egyszerű, terminálban futtatható kaszinó Pythonban.

Játékok:
  * Blackjack (21)
  * Rulett (európai, egy nullás)
  * Nyerőgép (slot)

Indítás:
    python3 casino.py

A játék nem használ külső könyvtárat, csak a Python standard library-t.
"""

import random
import sys

# --------------------------------------------------------------------------- #
#  Beállítások
# --------------------------------------------------------------------------- #

START_BALANCE = 1000          # Kezdő zsetonmennyiség
CURRENCY = "zseton"           # A pénznem megnevezése


# --------------------------------------------------------------------------- #
#  Segédfüggvények (bevitel, kiírás)
# --------------------------------------------------------------------------- #

def line(char="─", width=60):
    """Vízszintes elválasztó vonal kiírása."""
    print(char * width)


def title(text):
    """Középre igazított cím keretben."""
    line("═")
    print(text.center(60))
    line("═")


def ask_int(prompt, min_value=None, max_value=None, allow_cancel=False):
    """
    Egész szám bekérése validálással.

    allow_cancel=True esetén az 'm' beírásával None-t ad vissza (kilépés/menü).
    """
    while True:
        raw = input(prompt).strip().lower()
        if allow_cancel and raw in ("m", "menu", "menü", "vissza"):
            return None
        try:
            value = int(raw)
        except ValueError:
            print("  → Kérlek, egész számot adj meg!")
            continue
        if min_value is not None and value < min_value:
            print(f"  → A minimum {min_value}.")
            continue
        if max_value is not None and value > max_value:
            print(f"  → A maximum {max_value}.")
            continue
        return value


def ask_bet(balance):
    """
    Tét bekérése. Visszaad egy pozitív egészt, vagy None-t, ha a játékos
    vissza akar lépni a menübe ('m').
    """
    prompt = f"  Tét (1–{balance}, vagy 'm' a menühöz): "
    return ask_int(prompt, min_value=1, max_value=balance, allow_cancel=True)


def yes_no(prompt):
    """Igen/nem kérdés. Igen: i/igen/y/yes."""
    return input(prompt).strip().lower() in ("i", "igen", "y", "yes")


# --------------------------------------------------------------------------- #
#  Kártyapakli (Blackjackhez)
# --------------------------------------------------------------------------- #

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]


def new_deck():
    """Új, megkevert 52 lapos pakli."""
    deck = [(rank, suit) for suit in SUITS for rank in RANKS]
    random.shuffle(deck)
    return deck


def card_value(rank):
    """Egy lap alap-értéke (az ászt 11-nek számoljuk, később korrigálunk)."""
    if rank in ("J", "Q", "K"):
        return 10
    if rank == "A":
        return 11
    return int(rank)


def hand_value(hand):
    """
    Egy kéz összértéke. Az ászokat 11-ként számolja, majd 1-re csökkenti,
    amíg a kéz 21 fölött van.
    """
    total = sum(card_value(rank) for rank, _ in hand)
    aces = sum(1 for rank, _ in hand if rank == "A")
    while total > 21 and aces:
        total -= 10
        aces -= 1
    return total


def show_hand(name, hand, hide_first=False):
    """Egy kéz kiírása. hide_first=True esetén az első lap rejtett."""
    if hide_first:
        shown = "[??] " + " ".join(f"{r}{s}" for r, s in hand[1:])
        print(f"  {name}: {shown}")
    else:
        cards = " ".join(f"{r}{s}" for r, s in hand)
        print(f"  {name}: {cards}  (= {hand_value(hand)})")


# --------------------------------------------------------------------------- #
#  Blackjack
# --------------------------------------------------------------------------- #

def play_blackjack(balance):
    """Egy kör blackjack. Visszaadja a frissített egyenleget."""
    title("BLACKJACK (21)")
    print("  Cél: kerülj minél közelebb a 21-hez a nélkül, hogy túllépnéd.")
    print("  A blackjack (ász + 10-es lap) 3:2-t fizet.\n")

    bet = ask_bet(balance)
    if bet is None:
        return balance

    deck = new_deck()
    player = [deck.pop(), deck.pop()]
    dealer = [deck.pop(), deck.pop()]

    print()
    show_hand("Osztó", dealer, hide_first=True)
    show_hand("Te   ", player)
    print()

    player_bj = hand_value(player) == 21
    dealer_bj = hand_value(dealer) == 21

    # Természetes blackjack ellenőrzése
    if player_bj or dealer_bj:
        show_hand("Osztó", dealer)
        if player_bj and dealer_bj:
            print("  Mindkettőtöknek blackjack! Döntetlen, a tét visszajár.")
            return balance
        if player_bj:
            win = int(bet * 1.5)
            print(f"  BLACKJACK! Nyertél {win} {CURRENCY}-t (3:2)! 🎉")
            return balance + win
        print(f"  Az osztónak blackjackje van. Vesztettél {bet} {CURRENCY}-t.")
        return balance - bet

    # Játékos köre
    while hand_value(player) < 21:
        choice = input("  Húzol (h) vagy megállsz (m)? ").strip().lower()
        if choice in ("h", "húz", "huz", "hit"):
            player.append(deck.pop())
            show_hand("Te   ", player)
        elif choice in ("m", "megáll", "megall", "stand", "s"):
            break
        else:
            print("  → 'h' = húzás, 'm' = megállás.")

    player_total = hand_value(player)
    if player_total > 21:
        print(f"\n  Túllépted a 21-et ({player_total})! Vesztettél {bet} {CURRENCY}-t.")
        return balance - bet

    # Osztó köre – 17-ig húz
    print()
    show_hand("Osztó", dealer)
    while hand_value(dealer) < 17:
        dealer.append(deck.pop())
        show_hand("Osztó húz", dealer)
    dealer_total = hand_value(dealer)
    print()

    # Eredmény
    if dealer_total > 21:
        print(f"  Az osztó túllépte a 21-et ({dealer_total})! Nyertél {bet} {CURRENCY}-t! 🎉")
        return balance + bet
    if player_total > dealer_total:
        print(f"  {player_total} vs {dealer_total} – Nyertél {bet} {CURRENCY}-t! 🎉")
        return balance + bet
    if player_total < dealer_total:
        print(f"  {player_total} vs {dealer_total} – Vesztettél {bet} {CURRENCY}-t.")
        return balance - bet
    print(f"  {player_total} vs {dealer_total} – Döntetlen, a tét visszajár.")
    return balance


# --------------------------------------------------------------------------- #
#  Rulett (európai, egy nullás)
# --------------------------------------------------------------------------- #

RED_NUMBERS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}


def roulette_color(number):
    """Egy szám színe a ruletten."""
    if number == 0:
        return "zöld"
    return "piros" if number in RED_NUMBERS else "fekete"


def play_roulette(balance):
    """Egy kör rulett. Visszaadja a frissített egyenleget."""
    title("RULETT (európai)")
    print("  Fogadási lehetőségek:")
    print("    1) Egy számra (0–36)   – nyeremény 35:1")
    print("    2) Piros / fekete      – nyeremény 1:1")
    print("    3) Páros / páratlan     – nyeremény 1:1")
    print("    4) Alsó (1–18) / Felső (19–36) – nyeremény 1:1\n")

    bet = ask_bet(balance)
    if bet is None:
        return balance

    kind = ask_int("  Fogadás típusa (1–4): ", min_value=1, max_value=4)

    guess = None
    if kind == 1:
        guess = ask_int("  Melyik számra (0–36)? ", min_value=0, max_value=36)
    elif kind == 2:
        guess = input("  piros vagy fekete? ").strip().lower()
        while guess not in ("piros", "fekete", "p", "f"):
            guess = input("  → 'piros' vagy 'fekete': ").strip().lower()
        guess = "piros" if guess in ("piros", "p") else "fekete"
    elif kind == 3:
        guess = input("  páros vagy páratlan? ").strip().lower()
        while guess not in ("páros", "paros", "páratlan", "paratlan", "p", "pl"):
            guess = input("  → 'páros' vagy 'páratlan': ").strip().lower()
        guess = "páros" if guess in ("páros", "paros", "p") else "páratlan"
    else:  # kind == 4
        guess = input("  alsó vagy felső? ").strip().lower()
        while guess not in ("alsó", "also", "felső", "felso", "a", "f"):
            guess = input("  → 'alsó' vagy 'felső': ").strip().lower()
        guess = "alsó" if guess in ("alsó", "also", "a") else "felső"

    result = random.randint(0, 36)
    color = roulette_color(result)
    print(f"\n  A golyó a(z) {result} ({color}) számon állt meg.\n")

    # Kiértékelés
    won = False
    payout = 0

    if kind == 1:
        if result == guess:
            won, payout = True, bet * 35
    elif result == 0:
        won = False  # a nulla minden külső fogadásnál veszít
    elif kind == 2:
        if color == guess:
            won, payout = True, bet
    elif kind == 3:
        is_even = result % 2 == 0
        if (guess == "páros" and is_even) or (guess == "páratlan" and not is_even):
            won, payout = True, bet
    elif kind == 4:
        is_low = 1 <= result <= 18
        if (guess == "alsó" and is_low) or (guess == "felső" and not is_low):
            won, payout = True, bet

    if won:
        print(f"  Nyertél {payout} {CURRENCY}-t! 🎉")
        return balance + payout
    print(f"  Vesztettél {bet} {CURRENCY}-t.")
    return balance - bet


# --------------------------------------------------------------------------- #
#  Nyerőgép (slot)
# --------------------------------------------------------------------------- #

# (szimbólum, súly) – a kisebb súly ritkább szimbólumot jelent
SLOT_SYMBOLS = [
    ("🍒", 30),
    ("🍋", 25),
    ("🔔", 20),
    ("⭐", 13),
    ("7️⃣", 8),
    ("💎", 4),
]

# Három egyforma szimbólum kifizetése (a tét szorzója)
SLOT_PAYOUTS = {
    "💎": 50,
    "7️⃣": 25,
    "⭐": 15,
    "🔔": 10,
    "🍋": 5,
    "🍒": 3,
}


def spin_reels():
    """Három tárcsa pörgetése a súlyok szerint."""
    symbols = [s for s, _ in SLOT_SYMBOLS]
    weights = [w for _, w in SLOT_SYMBOLS]
    return random.choices(symbols, weights=weights, k=3)


def play_slots(balance):
    """Egy kör nyerőgép. Visszaadja a frissített egyenleget."""
    title("NYERŐGÉP")
    print("  Kifizetések (tét szorzói):")
    print("    Három 💎 = 50x   |  Három 7️⃣ = 25x  |  Három ⭐ = 15x")
    print("    Három 🔔 = 10x   |  Három 🍋 = 5x   |  Három 🍒 = 3x")
    print("    Két 🍒 = 2x      |  Egy 🍒 = 1x (a tét visszajár)\n")

    bet = ask_bet(balance)
    if bet is None:
        return balance

    reels = spin_reels()
    print(f"\n  ┌────────────────┐")
    print(f"  │   {reels[0]}   {reels[1]}   {reels[2]}   │")
    print(f"  └────────────────┘\n")

    # Kiértékelés
    if reels[0] == reels[1] == reels[2]:
        mult = SLOT_PAYOUTS[reels[0]]
        win = bet * mult
        print(f"  JACKPOT! Három egyforma ({reels[0]}) – {mult}x! Nyertél {win} {CURRENCY}-t! 🎉")
        return balance + win

    cherries = reels.count("🍒")
    if cherries == 2:
        win = bet * 2
        print(f"  Két 🍒 – 2x! Nyertél {win} {CURRENCY}-t! 🎉")
        return balance + win
    if cherries == 1:
        print(f"  Egy 🍒 – a téted ({bet}) visszajár.")
        return balance

    print(f"  Nincs nyeremény. Vesztettél {bet} {CURRENCY}-t.")
    return balance - bet


# --------------------------------------------------------------------------- #
#  Főmenü / játékciklus
# --------------------------------------------------------------------------- #

GAMES = {
    "1": ("Blackjack", play_blackjack),
    "2": ("Rulett", play_roulette),
    "3": ("Nyerőgép", play_slots),
}


def main():
    balance = START_BALANCE

    print()
    title("🎰  TERMINÁL KASZINÓ  🎰")
    print(f"  Üdv! Kaptál {START_BALANCE} {CURRENCY}-t. Sok szerencsét!\n")

    while True:
        line()
        print(f"  Egyenleged: {balance} {CURRENCY}")
        line()
        print("  Válassz játékot:")
        print("    1) Blackjack")
        print("    2) Rulett")
        print("    3) Nyerőgép")
        print("    0) Kilépés")

        choice = input("  Választásod: ").strip()

        if choice == "0":
            break

        if choice not in GAMES:
            print("  → Érvénytelen választás.\n")
            continue

        name, game_fn = GAMES[choice]
        print()
        balance = game_fn(balance)
        print()

        if balance <= 0:
            print("  Elfogytak a zsetonjaid! Vége a játéknak. 💸")
            break

        if not yes_no("  Játszol tovább? (i/n) "):
            break

    print()
    title("VISZLÁT!")
    if balance > START_BALANCE:
        print(f"  Nyereséggel távozol: {balance} {CURRENCY} "
              f"(+{balance - START_BALANCE}). Gratulálok! 🏆")
    elif balance < START_BALANCE:
        print(f"  Maradt: {balance} {CURRENCY} "
              f"({balance - START_BALANCE}). Legközelebb több szerencsét!")
    else:
        print(f"  Nullszaldóval távozol: {balance} {CURRENCY}.")
    print()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\n  Megszakítva. Viszlát! 👋\n")
        sys.exit(0)
