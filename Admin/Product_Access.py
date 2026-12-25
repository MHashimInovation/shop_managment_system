import pyfiglet
from termcolor import colored

def access_products (items):
    show= pyfiglet.figlet_format("Search Section",font="small",)
    print(colored(show,"blue",["bold"]))
     
    while True:
        
        print("-------------Chose Option📃-----------\n 1:Watch Products🔍 \n 0:Back To Home🏠")
        
        try:
            option=int(input("Enter Option By Number 1️⃣ 0️⃣ :-"))
            if option == 1:
                while True:
                
                    print("----------------For exit Enter 0🔙 -------- ")
                    keys=items.keys()
                    for single in keys:
                        print(single)   
                    search_cat=(input("Enter Product Category Name🖥:-")).strip()
                    if not search_cat:
                        print("--------Error:-- Enter Valid Value Inlaid value OR Empty Input not Expected----------")
                        continue
                    if search_cat == "0":
                        print("-----------------Returning To Home🏠.....")
                        break    
                    compare_cat=next((name for name in items if name.casefold() == search_cat.casefold()),None )   
                    if compare_cat is None:
                        print("---------------The Category is not exists🧐....---------------")
                        continue
                    else:
                        while True:  
                            print("--------------Type 0 Step Back◀--------------") 
                            cat=items[compare_cat]
                            print("Available Products")
                            for products in cat:
                                print("\n",products["Product_Name"],"\n")
                            found=False     
                            search_product=input("Chose Product:-").strip()
                            if not search_product:
                                print("--------Error:-- Enter Valid Value Inlaid value OR Empty Input not Expected----------")
                                continue
                            elif search_product == "0":
                                print("-------------------Back......")
                                break
                            else:
                                for products in cat:
                                    if products["Product_Name"].casefold() == search_product.casefold():
                                        print("\n -----------Product Found------------")
                                        for key,value in products.items():
                                            print(f"-{key}: --|{value}") 
                                        found=True
                                        break
                            if not found:
                                print("------------------Product Not Found----------------")  
                                        
            elif option == 0 : 
                print("----------By By💞☺-----------")
                break  
            else:
                print("------------------Wrong Option Chosen Try Again..........❌")   
        except (ValueError,TypeError) as Error:
            print(f"-------Caused Error...❌:-{Error}")        
        except (KeyboardInterrupt,EOFError):
            print("-----------------Have A Good Day-The program is closing.......🤗")   
            break    

# ---------------------------------------------------------------
