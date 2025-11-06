{\rtf1\ansi\ansicpg1252\cocoartf2865
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx720\tx1440\tx2160\tx2880\tx3600\tx4320\tx5040\tx5760\tx6480\tx7200\tx7920\tx8640\pardirnatural\partightenfactor0

\f0\fs24 \cf0 A=10;B=20\
def calculate_something_complex(a,b):\
 result=a*a + b*b + 2*a*b\
 return result\
x=calculate_something_complex(A,B)\
print(f'The final result is \{x\}')\
\
def do_another_thing(input_list):\
  I=0\
  for item in input_list:\
   if item % 2 == 0:\
    I += item\
  return I\
\
data=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]\
y=do_another_thing(data)\
print(f'Another value: \{y\}')}