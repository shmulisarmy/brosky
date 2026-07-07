from utils.colors import grey, yellow
def log(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"{func.__name__}({args}, {kwargs}) -> {result}")
        return result
    return wrapper


def log_with_out_first_arg(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"\n{grey(func.__name__)}({args[1:]}, {kwargs}) -> {result}")
        return result
    return wrapper



def get_caller_location(depth: int = 1) -> str:
    import inspect
    frame = inspect.currentframe()
    for _ in range(depth):
        if frame is None:
            return "unknown"
        frame = frame.f_back

    if frame is None:
        return "unknown"

    return f"{frame.f_code.co_filename}:{frame.f_lineno}"


def track(type_: type) -> type:
    def __post_init__(self, *args, **kwargs):
        self.created_at = get_caller_location(3)
   
        
    type_.__post_init__ = __post_init__
    return type_