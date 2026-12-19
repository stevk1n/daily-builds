"""Calculate drop odds for independent rolls from a weighted CSV table."""
import argparse
import csv
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
import re


def load_table(path):
    weights = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        if next(reader, None) != ["item", "weight"]:
            raise ValueError("expected CSV header item,weight")
        for row in reader:
            if len(row) != 2:
                raise ValueError(f"line {reader.line_num}: expected two columns")
            item, weight = (value.strip() for value in row)
            if not item or item in weights:
                raise ValueError(f"line {reader.line_num}: missing or duplicate item name")
            if not re.fullmatch(r"[0-9]{1,12}", weight) or int(weight) < 1:
                raise ValueError(f"line {reader.line_num}: weight must be a positive integer (up to 12 digits)")
            weights[item] = int(weight)
    if not weights:
        raise ValueError("table contains no items")
    return weights


def odds(item_weight, total_weight, attempts):
    single = Fraction(item_weight, total_weight)
    dry = (1 - single) ** attempts
    return single, 1 - dry, dry


def percent(value):
    if 0 < value < Fraction(1, 100_000_000):
        return "<0.000001%"
    if 0 < 1 - value < Fraction(1, 100_000_000):
        return ">99.999999%"
    with localcontext() as ctx:
        ctx.prec = 24
        return f"{Decimal(value.numerator) / Decimal(value.denominator):.6%}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", help="CSV file with item,weight columns")
    parser.add_argument("item", help="exact item name (case-sensitive)")
    parser.add_argument("--attempts", type=int, default=10, help="number of independent rolls, 0 to 1000")
    args = parser.parse_args(argv)
    if not 0 <= args.attempts <= 1000:
        parser.error("--attempts must be between 0 and 1000")
    try:
        weights = load_table(args.table)
        if args.item not in weights:
            raise ValueError(f"unknown item: {args.item!r}")
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"loot odds: {exc}\n")
    single, found, dry = odds(weights[args.item], sum(weights.values()), args.attempts)
    print(f"Per roll: {percent(single)}")
    print(f"At least one in {args.attempts}: {percent(found)}")
    print(f"None in {args.attempts}: {percent(dry)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
