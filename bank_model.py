
class RandomGenerator:

    def __init__(self, seed=42):
        self.z = seed
        self.a = 1664525
        self.c = 1013904223
        self.m = 2 ** 32

    def generate(self):
        self.z = (self.a * self.z + self.c) % self.m
        return self.z / self.m

def get_interarrival_time(rn):

    if rn < 0.15:
        return 0
    elif rn < 0.40:
        return 1
    elif rn < 0.65:
        return 2
    else:
        return 3

def get_service_type(rn):

    if rn < 0.30:
        return "Account Service"
    else:
        return "Deposit/Withdraw"

def get_teller_service_time(rn):

    if rn < 0.20:
        return 2
    elif rn < 0.50:
        return 3
    else:
        return 4

def get_account_service_time(rn):

    if rn < 0.20:
        return 4
    elif rn < 0.70:
        return 6
    else:
        return 8

def generate_customers(number, generator):

    customers = []
    arrival_time = 0

    for i in range(number):

        if i == 0:
            arrival_rn = None
            interarrival = 0

        else:
            arrival_rn = generator.generate()
            interarrival = get_interarrival_time(arrival_rn)

            arrival_time += interarrival

        service_rn = generator.generate()
        service_type = get_service_type(service_rn)

        service_time_rn = generator.generate()

        if service_type == "Account Service":
            service_time = get_account_service_time(service_time_rn)
        else:
            service_time = get_teller_service_time(service_time_rn)

        customer = {
            "id": i + 1,
            "arrival_rn": arrival_rn,
            "interarrival": interarrival,
            "arrival_time": arrival_time,
            "service_rn": service_rn,
            "service_type": service_type,
            "service_time_rn": service_time_rn,
            "service_time": service_time
        }

        customers.append(customer)

    return customers

def choose_queue(service_type, drive_in_waiting):

    if service_type == "Account Service":
        return "Customer Service"

    elif drive_in_waiting < 2:
        return "Drive-in Teller"

    else:
        return "Inside Teller"