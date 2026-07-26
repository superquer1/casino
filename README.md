# 🎰 Terminál Kaszinó

Egy egyszerű, terminálban futtatható kaszinó Pythonban. Külső könyvtár nélkül,
csak a Python standard library-t használja.

## Játékok

| Játék | Leírás | Kifizetés |
|-------|--------|-----------|
| **Blackjack (21)** | Kerülj minél közelebb a 21-hez az osztó ellen. | 1:1, blackjack 3:2 |
| **Rulett** | Európai rulett (egy nullás): szám, szín, páros/páratlan, alsó/felső. | 35:1 vagy 1:1 |
| **Nyerőgép (slot)** | Három tárcsa, súlyozott szimbólumok. | 3x–50x |

## Indítás

```bash
python3 casino.py
```

Nincs telepítendő függőség. Python 3.6+ szükséges.

## Tesztek

A játék logikáját (blackjack lapérték, rulett szín/nulla szabály, pakli,
nyerőgép tárcsák) egy `unittest`-alapú tesztkészlet fedi le – szintén külső
függőség nélkül:

```bash
python3 -m unittest -v
```

## Hogyan működik

- A játékot **1000 zsetonnal** kezded.
- Minden kör előtt megadhatsz egy tétet (vagy `m`-mel visszaléphetsz a menübe).
- A játék addig tart, amíg ki nem lépsz (`0`), vagy el nem fogynak a zsetonjaid.
- A végén megtudod, nyereséggel vagy veszteséggel távozol-e.

### Vezérlés röviden

- **Blackjack:** `h` = húzás, `m` = megállás
- **Rulett:** válaszd a fogadás típusát (1–4), majd add meg a tippedet
- **Nyerőgép:** csak a tétet kell megadnod, a többi automatikus

Jó szórakozást és sok szerencsét! 🍀
