from datetime import date, timedelta

def ages(day, birth):
    d = date(1970, 1, 1) + timedelta(days=day)

    def age_for(month, day_value):
        delta = d.year - birth
        return delta if (d.month, d.day) >= (month, day_value) else delta - 1

    return (age_for(12, 1), age_for(1, 1), age_for(12, 31))
