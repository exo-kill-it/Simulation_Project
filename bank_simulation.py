from bank_model import RandomGenerator
from bank_model import generate_customers
from bank_model import choose_queue
import matplotlib.pyplot as plt

class Server:

    def __init__(self, name, server_type):

        self.name = name
        self.server_type = server_type
        self.available_time = 0
        self.total_customers = 0
        self.busy_time = 0

def get_available_server(server_list):

    return min(server_list, key=lambda server: server.available_time)

def count_waiting(results, queue_type, arrival_time):

    waiting = 0

    for customer in results:

        if (customer["server_type"] == queue_type
                and customer["start_time"] > arrival_time):

            waiting += 1

    return waiting

def serve_customer(customer, server, service_time):

    arrival_time = customer["arrival_time"]

    start_time = max(arrival_time, server.available_time)

    waiting_time = start_time - arrival_time

    end_time = start_time + service_time

    server.available_time = end_time
    server.total_customers += 1
    server.busy_time += service_time

    result = customer.copy()

    result["server"] = server.name
    result["server_type"] = server.server_type
    result["start_time"] = start_time
    result["end_time"] = end_time
    result["waiting_time"] = waiting_time

    return result

def run_simulation(number_of_customers, extra_employee=None):

    if number_of_customers <= 0:
        return [], []

    generator = RandomGenerator(42)

    customers = generate_customers(number_of_customers, generator)

    drive_in = [
        Server("Drive-in Teller 1", "Drive-in Teller")
    ]

    inside = [
        Server("Inside Teller 1", "Inside Teller")
    ]

    customer_service = [
        Server("Customer Service 1", "Customer Service")
    ]

    if extra_employee == "drive-in":

        drive_in.append(
            Server("Drive-in Teller 2", "Drive-in Teller")
        )

    elif extra_employee == "inside":

        inside.append(
            Server("Inside Teller 2", "Inside Teller")
        )

    elif extra_employee == "customer service":

        customer_service.append(
            Server("Customer Service 2", "Customer Service")
        )

    servers = drive_in + inside + customer_service

    results = []

    for customer in customers:

        arrival_time = customer["arrival_time"]

        if customer["service_type"] == "Account Service":

            queue_name = "Customer Service"

            selected_server = get_available_server(
                customer_service
            )

        else:

            drive_in_waiting = count_waiting(
                results,
                "Drive-in Teller",
                arrival_time
            )

            queue_name = choose_queue(
                customer["service_type"],
                drive_in_waiting
            )

            if queue_name == "Drive-in Teller":

                selected_server = get_available_server(
                    drive_in
                )

            else:

                selected_server = get_available_server(
                    inside
                )

        waiting_before = count_waiting(
            results,
            queue_name,
            arrival_time
        )

        result = serve_customer(
            customer,
            selected_server,
            customer["service_time"]
        )

        if result["waiting_time"] > 0:

            queue_length = waiting_before + 1

        else:

            queue_length = 0

        result["queue_length"] = queue_length

        results.append(result)

    return results, servers

def print_calendar(customers):

    print("\nARRIVAL CALENDAR")
    print("-" * 110)

    print(
        f"{'ID':<5}"
        f"{'Arrival RN':<16}"
        f"{'Interarrival':<15}"
        f"{'Arrival Time':<15}"
        f"{'Service RN':<16}"
        f"{'Service Type':<22}"
        f"{'Service Time RN':<18}"
        f"{'Service Time':<12}"
    )

    print("-" * 110)

    for customer in customers:

        arrival_rn = customer["arrival_rn"]

        if arrival_rn is None:
            arrival_rn = "-"

        print(
            f"{customer['id']:<5}"
            f"{str(arrival_rn):<16}"
            f"{customer['interarrival']:<15}"
            f"{customer['arrival_time']:<15}"
            f"{customer['service_rn']:<16.6f}"
            f"{customer['service_type']:<22}"
            f"{customer['service_time_rn']:<18.6f}"
            f"{customer['service_time']:<12}"
        )

def print_results(results):

    print("\nCUSTOMER RESULTS")
    print("-" * 125)

    for customer in results:

        print(
            f"Customer: {customer['id']} | "
            f"Arrival: {customer['arrival_time']} | "
            f"Type: {customer['service_type']} | "
            f"Server: {customer['server']} | "
            f"Service: {customer['service_time']} | "
            f"Start: {customer['start_time']} | "
            f"End: {customer['end_time']} | "
            f"Waiting: {customer['waiting_time']} | "
            f"Queue Length: {customer['queue_length']}"
        )

def calculate_statistics(results, servers):

    total_customers = len(results)

    if total_customers == 0:
        print("No customers to calculate.")
        return

    total_waiting_time = sum(
        customer["waiting_time"] for customer in results
    )

    customers_who_waited = sum(
        1 for customer in results
        if customer["waiting_time"] > 0
    )

    average_waiting_time = total_waiting_time / total_customers

    probability_of_waiting = (
        customers_who_waited / total_customers
    ) * 100

    print("\nSIMULATION STATISTICS")

    print("Total Customers:", total_customers)

    print(
        "Overall Average Waiting Time:",
        round(average_waiting_time, 2)
    )

    print(
        "Overall Probability of Waiting:",
        round(probability_of_waiting, 2), "%"
    )

    print("\nAVERAGE SERVICE TIME")

    service_types = [
        "Deposit/Withdraw",
        "Account Service"
    ]

    for service_type in service_types:

        selected_customers = [
            customer for customer in results
            if customer["service_type"] == service_type
        ]

        if len(selected_customers) > 0:

            total_service_time = sum(
                customer["service_time"]
                for customer in selected_customers
            )

            average_service_time = (
                total_service_time / len(selected_customers)
            )

            print(
                service_type, ":",
                round(average_service_time, 2)
            )

    print("\nQUEUE STATISTICS")

    queue_types = [
        "Drive-in Teller",
        "Inside Teller",
        "Customer Service"
    ]

    for queue_type in queue_types:

        queue_customers = [
            customer for customer in results
            if customer["server_type"] == queue_type
        ]

        if len(queue_customers) == 0:

            print("\nQueue:", queue_type)
            print("No customers.")
            continue

        total_queue_waiting = sum(
            customer["waiting_time"]
            for customer in queue_customers
        )

        queue_average_waiting = (
            total_queue_waiting / len(queue_customers)
        )

        queue_customers_who_waited = sum(
            1 for customer in queue_customers
            if customer["waiting_time"] > 0
        )

        queue_probability = (
            queue_customers_who_waited / len(queue_customers)
        ) * 100

        maximum_queue_length = max(
            customer["queue_length"]
            for customer in queue_customers
        )

        print("\nQueue:", queue_type)

        print(
            "Average Waiting Time:",
            round(queue_average_waiting, 2)
        )

        print(
            "Probability of Waiting:",
            round(queue_probability, 2), "%"
        )

        print(
            "Maximum Queue Length:",
            maximum_queue_length
        )

    print("\nEMPLOYEE STATISTICS")

    simulation_time = max(
        customer["end_time"] for customer in results
    )

    for server in servers:

        idle_time = simulation_time - server.busy_time

        if simulation_time > 0:

            idle_portion = (
                idle_time / simulation_time
            ) * 100

        else:

            idle_portion = 0

        print("\nEmployee:", server.name)

        print(
            "Customers Served:",
            server.total_customers
        )

        print(
            "Busy Time:",
            server.busy_time
        )

        print(
            "Idle Time:",
            idle_time
        )

        print(
            "Idle Time Portion:",
            round(idle_portion, 2), "%"
        )

    print("\nTHEORETICAL VS EXPERIMENTAL AVERAGES")

    teller_theoretical = 3.3

    teller_customers = [
        customer for customer in results
        if customer["service_type"] == "Deposit/Withdraw"
    ]

    if teller_customers:

        teller_experimental = sum(
            customer["service_time"]
            for customer in teller_customers
        ) / len(teller_customers)

        print(
            "Teller theoretical average:",
            teller_theoretical
        )

        print(
            "Teller experimental average:",
            round(teller_experimental, 2)
        )

    account_theoretical = 6.2

    account_customers = [
        customer for customer in results
        if customer["service_type"] == "Account Service"
    ]

    if account_customers:

        account_experimental = sum(
            customer["service_time"]
            for customer in account_customers
        ) / len(account_customers)

        print(
            "Customer Service theoretical average:",
            account_theoretical
        )

        print(
            "Customer Service experimental average:",
            round(account_experimental, 2)
        )

    interarrival_theoretical = 1.8

    if total_customers > 1:

        total_interarrival = sum(
            customer["interarrival"]
            for customer in results[1:]
        )

        interarrival_experimental = (
            total_interarrival / (total_customers - 1)
        )

        print(
            "Interarrival theoretical average:",
            interarrival_theoretical
        )

        print(
            "Interarrival experimental average:",
            round(interarrival_experimental, 2)
        )


def compare_extra_employees(number_of_customers):

    print("\nEXTRA EMPLOYEE EXPERIMENT")

    experiments = [
        ("Original Bank", None),
        ("Extra drive-in", "drive-in"),
        ("Extra inside", "inside"),
        ("Extra customer service", "customer service")
    ]

    for experiment_name, extra_employee in experiments:

        results, servers = run_simulation(
            number_of_customers,
            extra_employee
        )

        if results:

            total_waiting_time = sum(
                customer["waiting_time"]
                for customer in results
            )

            average_waiting_time = (
                total_waiting_time / len(results)
            )

            print(
                experiment_name,
                "| Overall Average Waiting:",
                round(average_waiting_time, 2)
            )

def plot_graphs(results, servers, number_of_customers):

    # 1. Average Waiting Time by Queue
    queue_types = [
        "Drive-in Teller",
        "Inside Teller",
        "Customer Service"
    ]

    average_waiting = []

    for queue_type in queue_types:

        queue_customers = [
            customer for customer in results
            if customer["server_type"] == queue_type
        ]

        if queue_customers:
            average = sum(
                customer["waiting_time"]
                for customer in queue_customers
            ) / len(queue_customers)
        else:
            average = 0

        average_waiting.append(average)

    plt.figure(figsize=(8, 5))
    bars = plt.bar(queue_types, average_waiting)

    plt.title("Average Waiting Time by Queue")
    plt.xlabel("Queue")
    plt.ylabel("Average Waiting Time (minutes)")
    plt.xticks(rotation=15)

    for i, bar in enumerate(bars):
        if average_waiting[i] == 0:
            label = "No customers"
        else:
            label = round(average_waiting[i], 2)

        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            str(label),
            ha="center",
            va="bottom"
        )

    plt.tight_layout()


    # 2. Theoretical vs Experimental Averages
    teller_customers = [
        customer for customer in results
        if customer["service_type"] == "Deposit/Withdraw"
    ]

    account_customers = [
        customer for customer in results
        if customer["service_type"] == "Account Service"
    ]

    if teller_customers:
        teller_experimental = sum(
            customer["service_time"]
            for customer in teller_customers
        ) / len(teller_customers)
    else:
        teller_experimental = 0

    if account_customers:
        account_experimental = sum(
            customer["service_time"]
            for customer in account_customers
        ) / len(account_customers)
    else:
        account_experimental = 0

    if len(results) > 1:
        interarrival_experimental = sum(
            customer["interarrival"]
            for customer in results[1:]
        ) / (len(results) - 1)
    else:
        interarrival_experimental = 0

    categories = [
        "Interarrival",
        "Teller Service",
        "Customer Service"
    ]

    theoretical = [1.8, 3.3, 6.2]

    experimental = [
        interarrival_experimental,
        teller_experimental,
        account_experimental
    ]

    x = range(len(categories))
    width = 0.35

    plt.figure(figsize=(8, 5))

    plt.bar(
        [i - width / 2 for i in x],
        theoretical,
        width,
        label="Theoretical"
    )

    plt.bar(
        [i + width / 2 for i in x],
        experimental,
        width,
        label="Experimental"
    )

    plt.title("Theoretical vs Experimental Averages")
    plt.xlabel("Category")
    plt.ylabel("Average Time (minutes)")
    plt.xticks(list(x), categories)
    plt.legend()
    plt.tight_layout()


    # 3. Employee Busy vs Idle Time
    simulation_time = max(
        customer["end_time"] for customer in results
    )

    employee_names = []
    busy_times = []
    idle_times = []

    for server in servers:

        employee_names.append(server.name)
        busy_times.append(server.busy_time)

        idle_time = simulation_time - server.busy_time
        idle_times.append(idle_time)

    x = range(len(employee_names))
    width = 0.35

    plt.figure(figsize=(9, 5))

    plt.bar(
        [i - width / 2 for i in x],
        busy_times,
        width,
        label="Busy Time"
    )

    plt.bar(
        [i + width / 2 for i in x],
        idle_times,
        width,
        label="Idle Time"
    )

    plt.title("Employee Busy vs Idle Time")
    plt.xlabel("Employee")
    plt.ylabel("Time (minutes)")
    plt.xticks(list(x), employee_names, rotation=15)
    plt.legend()
    plt.tight_layout()


    # 4. Extra Employee Experiment
    experiment_names = [
        "Original Bank",
        "Extra Drive-in",
        "Extra Inside",
        "Extra Customer Service"
    ]

    extra_options = [
        None,
        "drive-in",
        "inside",
        "customer service"
    ]

    experiment_averages = []

    for extra_employee in extra_options:

        experiment_results, experiment_servers = run_simulation(
            number_of_customers,
            extra_employee
        )

        if experiment_results:
            total_waiting = sum(
                customer["waiting_time"]
                for customer in experiment_results
            )

            average_waiting = (
                total_waiting / len(experiment_results)
            )
        else:
            average_waiting = 0

        experiment_averages.append(average_waiting)

    plt.figure(figsize=(9, 5))

    bars = plt.bar(
        experiment_names,
        experiment_averages
    )

    plt.title("Extra Employee Experiment")
    plt.xlabel("Experiment")
    plt.ylabel("Overall Average Waiting Time (minutes)")
    plt.xticks(rotation=15)

    for bar in bars:
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            str(round(bar.get_height(), 2)),
            ha="center",
            va="bottom"
        )

    plt.tight_layout()


    # 5. Waiting Time per Customer
    customer_ids = [
        customer["id"] for customer in results
    ]

    waiting_times = [
        customer["waiting_time"] for customer in results
    ]

    plt.figure(figsize=(8, 5))

    bars = plt.bar(customer_ids, waiting_times)

    plt.title("Waiting Time per Customer")
    plt.xlabel("Customer ID")
    plt.ylabel("Waiting Time (minutes)")
    plt.xticks(customer_ids)

    for bar in bars:
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            str(int(bar.get_height())),
            ha="center",
            va="bottom"
        )

    plt.tight_layout()

    # Display all graphs
    plt.show()

if __name__ == "__main__":

    number_of_customers = 10

    results, servers = run_simulation(number_of_customers)

    customers = [
        {
            "id": customer["id"],
            "arrival_rn": customer["arrival_rn"],
            "interarrival": customer["interarrival"],
            "arrival_time": customer["arrival_time"],
            "service_rn": customer["service_rn"],
            "service_type": customer["service_type"],
            "service_time_rn": customer["service_time_rn"],
            "service_time": customer["service_time"]
        }
        for customer in results
    ]

    print_calendar(customers)

    print_results(results)

    calculate_statistics(results, servers)

    compare_extra_employees(number_of_customers)

    plot_graphs(results, servers, number_of_customers)