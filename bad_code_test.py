A=10;B=20
def calculate_something_complex(a,b):
 result=a*a + b*b + 2*a*b
 return result
x=calculate_something_complex(A,B)
print(f'The final result is {x}')

def do_another_thing(input_list):
  I=0
  for item in input_list:
   if item % 2 == 0:
    I += item
  return I

data=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
y=do_another_thing(data)
print(f'Another value: {y}')
