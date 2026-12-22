


def positive_price_value(message):
    while True:
        try:
            number=float(input(message))
            if number <=0:
                print("------------The Value Should be Positive Int------------")
                continue
            return number
        except ValueError:
            print("--------Enter Float Int Values Only -----------") 
            
# -------------------------------------------------------------------------------------------
def positive_stock_value(display_message):
    while True:
        try:
            num=float(input(display_message))
            if num <=0:
                print("------------The Value Should be Positive Int------------")
                continue
            return num
        except ValueError:
            print("--------Enter whole numbers -----------")                        
                
                
# -------------------------------------------------------------------------------------------------------          
   