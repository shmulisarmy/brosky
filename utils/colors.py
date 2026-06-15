def green(text):
    return f"\033[92m{text}\033[0m"

def red(text):
    return f"\033[91m{text}\033[0m"

def yellow(text):
    return f"\033[93m{text}\033[0m"

def blue(text):
    return f"\033[94m{text}\033[0m"

def purple(text):
    return f"\033[95m{text}\033[0m"

def cyan(text):
    return f"\033[96m{text}\033[0m"

def white(text):
    return f"\033[97m{text}\033[0m"


def grey(text):
    return f"\033[90m{text}\033[0m"





all_colors = [
    cyan,
    green,
    red,
    yellow,
    blue,
    purple,
    white,
    grey    
]