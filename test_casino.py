#!/usr/bin/env python3
"""
Tesztek a Terminál Kaszinóhoz
=============================
A játék tiszta (bemenet nélküli) logikáját ellenőrzi: blackjack lapérték,
rulett szín/nulla szabály, pakli és nyerőgép tárcsák.

Csak a Python standard library-t használja (unittest).

Futtatás:
    python3 -m unittest -v
    # vagy
    python3 test_casino.py
"""

import unittest

import casino


# --------------------------------------------------------------------------- #
#  Blackjack – lapértékek
# --------------------------------------------------------------------------- #

class TestCardValue(unittest.TestCase):
    def test_number_cards(self):
        for rank in ("2", "3", "4", "5", "6", "7", "8", "9", "10"):
            self.assertEqual(casino.card_value(rank), int(rank))

    def test_face_cards_are_ten(self):
        for rank in ("J", "Q", "K"):
            self.assertEqual(casino.card_value(rank), 10)

    def test_ace_is_eleven(self):
        self.assertEqual(casino.card_value("A"), 11)


class TestHandValue(unittest.TestCase):
    @staticmethod
    def hand(*ranks):
        """Kéz építése a rangokból; a szín a teszt szempontjából közömbös."""
        return [(rank, "♠") for rank in ranks]

    def test_simple_sum(self):
        self.assertEqual(casino.hand_value(self.hand("10", "7")), 17)

    def test_natural_blackjack(self):
        self.assertEqual(casino.hand_value(self.hand("A", "K")), 21)

    def test_ace_demoted_to_avoid_bust(self):
        # 11 + 9 + 5 = 25 -> az ász 1-re csökken -> 15
        self.assertEqual(casino.hand_value(self.hand("A", "9", "5")), 15)

    def test_two_aces(self):
        # 11 + 11 = 22 -> egy ász 1-re csökken -> 12
        self.assertEqual(casino.hand_value(self.hand("A", "A")), 12)

    def test_three_aces(self):
        self.assertEqual(casino.hand_value(self.hand("A", "A", "A")), 13)

    def test_ace_stays_high_when_safe(self):
        # 11 + 9 = 20, nem kell csökkenteni
        self.assertEqual(casino.hand_value(self.hand("A", "9")), 20)

    def test_multi_ace_soft_hand(self):
        # A + A + 9 = 11 + 1 + 9 = 21
        self.assertEqual(casino.hand_value(self.hand("A", "A", "9")), 21)

    def test_hard_bust(self):
        self.assertEqual(casino.hand_value(self.hand("K", "Q", "5")), 25)


# --------------------------------------------------------------------------- #
#  Pakli
# --------------------------------------------------------------------------- #

class TestDeck(unittest.TestCase):
    def test_deck_has_52_cards(self):
        self.assertEqual(len(casino.new_deck()), 52)

    def test_deck_cards_are_unique(self):
        deck = casino.new_deck()
        self.assertEqual(len(set(deck)), 52)

    def test_deck_covers_all_ranks_and_suits(self):
        deck = casino.new_deck()
        expected = {(rank, suit) for suit in casino.SUITS for rank in casino.RANKS}
        self.assertEqual(set(deck), expected)


# --------------------------------------------------------------------------- #
#  Rulett
# --------------------------------------------------------------------------- #

class TestRoulette(unittest.TestCase):
    def test_zero_is_green(self):
        self.assertEqual(casino.roulette_color(0), "zöld")

    def test_red_numbers_are_red(self):
        for number in casino.RED_NUMBERS:
            self.assertEqual(casino.roulette_color(number), "piros")

    def test_non_red_numbers_are_black(self):
        for number in range(1, 37):
            if number not in casino.RED_NUMBERS:
                self.assertEqual(casino.roulette_color(number), "fekete")

    def test_colors_partition_1_to_36(self):
        # 18 piros + 18 fekete, átfedés nélkül
        reds = {n for n in range(1, 37) if casino.roulette_color(n) == "piros"}
        blacks = {n for n in range(1, 37) if casino.roulette_color(n) == "fekete"}
        self.assertEqual(len(reds), 18)
        self.assertEqual(len(blacks), 18)
        self.assertEqual(reds | blacks, set(range(1, 37)))
        self.assertEqual(reds & blacks, set())

    def test_red_numbers_set_size(self):
        self.assertEqual(len(casino.RED_NUMBERS), 18)


# --------------------------------------------------------------------------- #
#  Nyerőgép
# --------------------------------------------------------------------------- #

class TestSlots(unittest.TestCase):
    def test_spin_returns_three_symbols(self):
        reels = casino.spin_reels()
        self.assertEqual(len(reels), 3)

    def test_spin_symbols_are_valid(self):
        valid = {symbol for symbol, _ in casino.SLOT_SYMBOLS}
        for _ in range(200):
            for symbol in casino.spin_reels():
                self.assertIn(symbol, valid)

    def test_every_symbol_has_a_payout(self):
        symbols = {symbol for symbol, _ in casino.SLOT_SYMBOLS}
        self.assertEqual(set(casino.SLOT_PAYOUTS), symbols)

    def test_payouts_are_positive(self):
        for mult in casino.SLOT_PAYOUTS.values():
            self.assertGreater(mult, 0)

    def test_rarer_symbols_pay_more(self):
        # Kisebb súly (ritkább) -> nagyobb kifizetés kell legyen.
        weight = dict(casino.SLOT_SYMBOLS)
        ordered = sorted(casino.SLOT_PAYOUTS, key=lambda s: casino.SLOT_PAYOUTS[s])
        weights_in_payout_order = [weight[s] for s in ordered]
        self.assertEqual(
            weights_in_payout_order,
            sorted(weights_in_payout_order, reverse=True),
            "A nagyobb kifizetésű szimbólumnak ritkábbnak (kisebb súlyúnak) kell lennie.",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
