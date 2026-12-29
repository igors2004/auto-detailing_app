from datetime import time

SLOT_MINUTES = 30


OPENING_HOURS = {
    0: (time(8, 0), time(18, 0)),  # pon
    1: (time(8, 0), time(18, 0)),
    2: (time(8, 0), time(18, 0)),
    3: (time(8, 0), time(18, 0)),
    4: (time(8, 0), time(18, 0)),
    5: (time(9, 0), time(14, 0)),
    6: None,
}


def get_opening_hours(day):
    """Zwraca (otwarcie, zamknięcie) dla danego dnia albo None, gdy nieczynne."""
    return OPENING_HOURS[day.weekday()]


CANCEL_DEADLINE_HOURS = 24
