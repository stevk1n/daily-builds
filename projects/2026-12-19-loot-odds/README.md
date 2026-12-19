# Loot Odds

Check a game's weighted drop table before balancing it. See the chance of one drop, at least one drop over several rolls, or a dry streak over the same rolls.

From this folder, with Python 3.9+ and no extra packages:

```sh
python loot_odds.py example.csv "Ancient Key" --attempts 20
python -m unittest -v
```

In this example the key has a 5% chance per roll. After 20 independent rolls, the chance of finding at least one is about 64.15%, and the chance of finding none is about 35.85%.

Use your own UTF-8 CSV with the header `item,weight`, unique names and positive integer weights. Weights need not total 100. Quote an item name containing a comma in the CSV. Matching is case-sensitive. Each roll selects exactly one item and uses the same weights; this does not model pity timers, changing weights, or loot drawn without replacement. Include a row such as `No drop,50` if a roll can award nothing. The tool only reads the table.
