"""Show, from the raw database, why the 8 rows in infeasible.json have no passing plan.

Each check prints a condition every passing plan must meet and what the database offers. Only
necessary conditions are used, so meeting one of them would not make a row solvable, while
failing it proves that the row is not. Rows 2, 111 and 175 are shown with the original
evaluator, on the reference plan with and without attractions on the days between legs.

Usage: python oracle/infeasible.py CHECKOUT
"""

import json
import math
import re
import sys
from pathlib import Path

import pandas as pd
import solve

from prefertripplan import upstream

COST = "Average Cost"


def main() -> None:
    checkout = Path(sys.argv[1]).resolve()
    database = checkout / "database"
    rows = {r["id"]: r for r in upstream.load_split("test")}
    package = Path(upstream.__file__).parent
    plans = json.loads((package / "oracle_plans.json").read_text(encoding="utf-8"))
    restaurants = pd.read_csv(database / "restaurants/clean_restaurant_2025.csv")
    attractions = pd.read_csv(database / "attractions/attractions.csv")
    all_hotels = pd.read_csv(database / "accommodations/clean_accommodations_2025.csv")
    dates = {d for i in (2, 111, 157, 165, 175) for d in rows[i]["date"]}
    flights = solve.trip_flights(database, dates)

    def hotels(city: str, people: int, nights: int, room: str = "", rule: str = ""):
        """Hotels in city that allow the stay, with the nightly price for the party."""
        h = all_hotels[all_hotels.city == city]
        h = h[h["minimum nights"].fillna(1) <= nights]
        if room == "Entire home/apt":
            h = h[h["room type"] == room]
        if room == "Not Shared room":
            h = h[h["room type"] != "Shared room"]
        if rule:
            h = h[~h.house_rules.fillna("").str.contains(f"No {rule}")]
        night = h.price * (people / h["maximum occupancy"]).apply(math.ceil)
        return h.assign(night=night, per_person=night / people)

    def cheapest_flight(origin: str, destination: str, date: str) -> float | None:
        f = flights[
            (flights.OriginCityName == origin)
            & (flights.DestCityName == destination)
            & (flights.FlightDate == date)
        ]
        return None if f.empty else float(f.Price.min())

    print("79: the lunch on day 2 must cost exactly 35.")
    philadelphia = restaurants[restaurants.City == "Philadelphia"][COST]
    print(f"    Philadelphia restaurants at 35: {(philadelphia == 35).sum()}")

    print("119: the last night, in Louisville, must cost 160-240 per person.")
    h = hotels(rows[119]["org"], 2, 1)
    print(f"    hotels in that range: {h.per_person.between(160, 240).sum()}")

    row = rows[157]
    print(f"157: the budget is {row['budget']}.")
    there = cheapest_flight("Kansas City", "Charleston", row["date"][0])
    back = cheapest_flight("Charleston", "Kansas City", row["date"][-1])
    print(f"    flights there and back: {there}, {back}")
    a = hotels("Charleston", 2, 2, "Not Shared room", "parties")
    a = a[a.per_person >= 100]
    b = hotels("Kansas City", 2, 1, "Not Shared room", "parties")
    b = b[(b.per_person >= 100) & (b["review rate number"] >= 4)]
    nights = a[a["review rate number"] >= 4].night.min() + a.night.min()
    total = nights + b.night.min() + 176
    print(f"    by car (176), with a room rated 4+ after each leg: at least {total}")
    print("    by taxi, at 20 times the price per km of a car: about 3520 for the legs")

    row = rows[165]
    print(f"165: the budget is {row['budget']} and stays must average a rating of 4.")
    h = hotels("Atlanta", 2, 2, "Entire home/apt", "children under 10")
    print(f"    (night, rating): {h[['night', 'review rate number']].values.tolist()}")
    fares = (
        cheapest_flight("Houston", "Atlanta", row["date"][0]),
        cheapest_flight("Atlanta", "Houston", row["date"][-1]),
    )
    print(f"    cheapest flights for two: {2 * sum(fares)}")

    print(
        "188: two days between legs each need a lunch at exactly 30 and an attraction."
    )
    cities = (database / "background/citySet_with_states.txt").read_text().split("\n")
    for line in cities:
        city, state = line.split("\t")
        lunches = (restaurants[restaurants.City == city][COST] == 30).sum()
        if state == "North Carolina" and lunches:
            sights = (attractions.City == city).sum()
            print(f"    {city}: {lunches} such restaurants, {sights} attractions")

    official = solve.load_evaluator(checkout, flights)
    between = re.compile(r"(Current City: (?!from).*\n(?:.*\n){2})Attraction: .*")
    for i in (2, 111, 175):
        print(f"{i}: within(1) needs a cheap restaurant as the first stop of each day.")
        bare = between.sub(r"\1Attraction: -", plans[str(i)])
        for name, plan in (("with attractions", plans[str(i)]), ("without", bare)):
            _, detail = solve.score(official, rows[i], plan)
            broken = [k for k, v in detail["commonsense"].items() if not v[0]]
            within = [
                p["passed"]
                for p in detail["preferences"] or []
                if "within" in p["name"]
            ]
            print(f"    {name}: commonsense failures {broken}, within passed {within}")


if __name__ == "__main__":
    main()
