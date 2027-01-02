"""Pure Home Assistant presence predicates used by the OpenCastKits bridge."""


def bedroom_eligible(occupied, first_asleep, second_asleep, hour, minute):
    return bool(occupied and not first_asleep and not second_asleep and
                (int(hour), int(minute)) < (22, 0))
