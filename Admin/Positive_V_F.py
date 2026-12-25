

import math


def positive_price_value(message):
    while True:
        try:
            number=float(input(message))
            if not math.isfinite(number) or number <= 0:
                print("------------The Value Must Be a Finite Number Greater Than Zero------------")
                continue
            return number
        except ValueError:
            print("--------Enter a Valid Price -----------")
            
# -------------------------------------------------------------------------------------------
def positive_stock_value(display_message):
    while True:
        try:
            num=int(input(display_message))
            if num < 0:
                print("------------The Value Must Be a Non-negative Whole Number------------")
                continue
            return num
        except ValueError:
            print("--------Enter a Whole Number -----------")
                
                
# -------------------------------------------------------------------------------------------------------          
   