"""排队题的数值复核（第 41 至 50 题）。"""

from math import ceil, floor


def mm1(arrival, service):
    assert 0 < arrival < service
    rho = arrival / service
    mean = rho / (1 - rho)
    sojourn = mean / arrival
    queued = mean - rho
    return rho, mean, sojourn, queued, queued / arrival


def rejection(arrival, service, capacity):
    weights = [(arrival / service)**n for n in range(int(capacity) + 1)]
    return weights[-1] / sum(weights)


def queue(number, f):
    if number == 45:
        a, b = f["arrival_A"], f["arrival_B"]
        _, _, sojourn, _, _ = mm1(a + b, f["service_rate"])
        return sojourn, a * sojourn, b * sojourn
    arrival = f["arrival_rate"]
    if number == 46:
        limit = f["max_sojourn_hours"]
        return next(service for service in range(floor(arrival) + 1, ceil(arrival + 1 / limit) + 1)
                    if mm1(arrival, service)[2] <= limit),
    if number == 49:
        return next((service for service in (f["lower_service_rate"], f["higher_service_rate"])
                     if service > arrival and mm1(arrival, service)[2] <= f["max_sojourn_hours"]), "infeasible"),
    service = f["service_rate"]
    if number in (42, 47, 50):
        block = rejection(arrival, service, f["capacity"])
        admitted = arrival * (1 - block)
        if number == 47:
            return block <= f["max_blocking"],
        if number == 50:
            return admitted >= f["min_admitted_rate"],
        return block, admitted
    if number == 48 and service <= arrival:
        return False,
    rho, mean, sojourn, queued, wait = mm1(arrival, service)
    if number == 41:
        return mean, sojourn
    if number == 43:
        return rho**int(f["occupancy_threshold"]),
    if number == 44:
        return queued, wait
    if number == 48:
        return queued <= f["max_queue_size"],
    raise ValueError(number)
