from colors import grey
from colors import yellow
def log(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"{func.__name__}({args}, {kwargs}) -> {result}")
        return result
    return wrapper


def log_with_out_first_arg(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"{grey(func.__name__)}({args[1:]}, {kwargs}) -> {result}")
        return result
    return wrapper