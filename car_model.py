from bank_model import RandomGenerator

SHOWROOM_MAX = 5
INVENTORY_MAX = 10

demand_values = [0, 1, 2, 3]
demand_probs = [0.20, 0.34, 0.36, 0.10]

lead_values = [1, 2, 3]
lead_probs = [0.40, 0.35, 0.25]


def build_table(values, probs):

    table = []
    low = 0

    for i in range(len(values)):

        high = round(low + probs[i], 2)

        table.append({
            "value": values[i],
            "prob": probs[i],
            "low": low,
            "high": high
        })

        low = high

    return table


def lookup(table, rn):

    for row in table:

        if rn < row["high"]:
            return row["value"]

    return table[-1]["value"]


def theoretical_mean(table):

    total = 0

    for row in table:
        total += row["value"] * row["prob"]

    return total


def print_table(name, table):

    print("\n" + name + " CUMULATIVE TABLE")
    print("-" * 60)

    print(
        f"{'Value':<10}"
        f"{'Probability':<14}"
        f"{'Cumulative':<14}"
        f"{'RN Range':<20}"
    )

    print("-" * 60)

    for row in table:

        rn_range = f"{row['low']:.2f} - {row['high']:.2f}"

        print(
            f"{row['value']:<10}"
            f"{row['prob']:<14.2f}"
            f"{row['high']:<14.2f}"
            f"{rn_range:<20}"
        )

    print("-" * 60)
    print("Theoretical mean:", round(theoretical_mean(table), 2))


class CarDealer:

    def __init__(self, review_period=3, demand_seed=42, lead_seed=7):

        self.review_period = review_period

        self.demand_table = build_table(demand_values, demand_probs)
        self.lead_table = build_table(lead_values, lead_probs)

        self.demand_generator = RandomGenerator(demand_seed)
        self.lead_generator = RandomGenerator(lead_seed)

        self.showroom = 4
        self.inventory = 3

        self.orders = [[5, 3]]

        self.records = []

    def receive_cars(self, quantity):

        to_showroom = min(quantity, SHOWROOM_MAX - self.showroom)
        self.showroom += to_showroom

        quantity -= to_showroom

        to_inventory = min(quantity, INVENTORY_MAX - self.inventory)
        self.inventory += to_inventory

    def sell_cars(self, demand):

        from_inventory = min(demand, self.inventory)
        self.inventory -= from_inventory

        remaining = demand - from_inventory

        from_showroom = min(remaining, self.showroom)
        self.showroom -= from_showroom

        lost = remaining - from_showroom
        sold = from_inventory + from_showroom

        return sold, lost

    def simulate_day(self, day):

        days_until = None

        for order in self.orders:

            diff = order[1] - day

            if days_until is None or diff < days_until:
                days_until = diff

        received = 0

        for order in self.orders[:]:

            if order[1] == day:

                received += order[0]
                self.receive_cars(order[0])
                self.orders.remove(order)

        begin_showroom = self.showroom
        begin_inventory = self.inventory

        demand_rn = self.demand_generator.generate()
        demand = lookup(self.demand_table, demand_rn)

        sold, lost = self.sell_cars(demand)

        order_quantity = 0
        lead_rn = None
        lead_time = None

        if day % self.review_period == 0:

            on_order = 0

            for order in self.orders:
                on_order += order[0]

            order_quantity = (
                SHOWROOM_MAX + INVENTORY_MAX
                - self.showroom - self.inventory - on_order
            )

            if order_quantity > 0:

                lead_rn = self.lead_generator.generate()
                lead_time = lookup(self.lead_table, lead_rn)

                self.orders.append([order_quantity, day + 1 + lead_time])

            else:
                order_quantity = 0

        record = {
            "day": day,
            "cycle": (day - 1) // self.review_period + 1,
            "days_until": days_until,
            "received": received,
            "begin_showroom": begin_showroom,
            "begin_inventory": begin_inventory,
            "demand_rn": demand_rn,
            "demand": demand,
            "sold": sold,
            "lost": lost,
            "end_showroom": self.showroom,
            "end_inventory": self.inventory,
            "order_quantity": order_quantity,
            "lead_rn": lead_rn,
            "lead_time": lead_time
        }

        self.records.append(record)

    def run(self, number_of_days):

        for day in range(1, number_of_days + 1):
            self.simulate_day(day)

        return self.records


def print_calendar(records):

    print("\nCAR DEALER CALENDAR")
    print("-" * 140)

    print(
        f"{'Day':<5}"
        f"{'Cycle':<7}"
        f"{'DaysUntil':<11}"
        f"{'Received':<10}"
        f"{'ShowB':<7}"
        f"{'InvB':<6}"
        f"{'DemandRN':<11}"
        f"{'Demand':<8}"
        f"{'Sold':<6}"
        f"{'Lost':<6}"
        f"{'ShowE':<7}"
        f"{'InvE':<6}"
        f"{'OrderQty':<10}"
        f"{'LeadRN':<11}"
        f"{'LeadTime':<9}"
    )

    print("-" * 140)

    for r in records:

        days_until = "-"
        lead_rn = "-"
        lead_time = "-"
        order_qty = "-"

        if r["days_until"] is not None:
            days_until = r["days_until"]

        if r["lead_rn"] is not None:
            lead_rn = f"{r['lead_rn']:.4f}"
            lead_time = r["lead_time"]

        if r["order_quantity"] > 0:
            order_qty = r["order_quantity"]

        print(
            f"{r['day']:<5}"
            f"{r['cycle']:<7}"
            f"{str(days_until):<11}"
            f"{r['received']:<10}"
            f"{r['begin_showroom']:<7}"
            f"{r['begin_inventory']:<6}"
            f"{r['demand_rn']:<11.4f}"
            f"{r['demand']:<8}"
            f"{r['sold']:<6}"
            f"{r['lost']:<6}"
            f"{r['end_showroom']:<7}"
            f"{r['end_inventory']:<6}"
            f"{str(order_qty):<10}"
            f"{lead_rn:<11}"
            f"{str(lead_time):<9}"
        )


if __name__ == "__main__":

    dealer = CarDealer(review_period=3)

    print("Showroom:", dealer.showroom)
    print("Inventory:", dealer.inventory)
    print("Pending order: 5 cars arriving after 2 days")
    print("Review period N:", dealer.review_period)

    print_table("DEMAND", dealer.demand_table)
    print_table("LEAD TIME", dealer.lead_table)

    records = dealer.run(10)

    print_calendar(records)
