def hello_world():
    print("Hello, World!")

def calculate_sum(a, b):
    return a + b

class Calculator:
    def __init__(self):
        self.result = 0
    
    def add(self, x, y):
        self.result = x + y
        return self.result

# This is a sample Python file for testing
calc = Calculator()
result = calc.add(5, 3)
print(f"The result is: {result}")
