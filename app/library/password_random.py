from random import choice


def random_password(number, lower, upper, digits, wight):
    str_lower = "abcdefghijkmnopqrstuvwxyz"
    str_digits = "0123456789"
    str_wight = "!@#$%^&*()_~-?><"
    str_upper = str_lower.upper()
    password = ""
    str_password = ""

    if lower:
        str_password += str_lower
    if upper:
        str_password += str_upper
    if digits:
        str_password += str_digits + str_digits
    if wight:
        str_password += str_wight + str_wight

    if not str_password:
        return ""
    for i in range(number):
        password += choice(str_password)

    return password



