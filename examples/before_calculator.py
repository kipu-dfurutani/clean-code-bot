import math

def calc(a,b,op):
    if op == "add":
        return a+b
    elif op == "sub":
        return a-b
    elif op == "mul":
        return a*b
    elif op == "div":
        if b == 0:
            return "error"
        return a/b
    elif op == "pow":
        return a**b
    elif op == "sqrt":
        if a < 0:
            return "error"
        return math.sqrt(a)
    elif op == "mod":
        if b == 0:
            return "error"
        return a%b
    else:
        return "unknown"

def process(data):
    results = []
    for item in data:
        r = calc(item[0], item[1], item[2])
        if r == "error":
            print("Error for", item)
        else:
            results.append(r)
    return results

data = [
    (10, 5, "add"),
    (10, 0, "div"),
    (-4, 0, "sqrt"),
    (7, 3, "mod"),
    (2, 8, "pow"),
]

res = process(data)
print(res)
