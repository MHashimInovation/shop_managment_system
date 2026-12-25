import pyfiglet
from termcolor import colored
from Positive_V_F import positive_price_value 
from Positive_V_F import positive_stock_value
from Data import InventoryStorageError, save_products

def Add_Items(store):
    show= pyfiglet.figlet_format("Add Section",font="small",)
    print(colored(show,"yellow",["bold"]))
    # ----------------------------------------
    while True:  
        # ------------------------------------
        print("1:Add New Product🎮\n0:Back To Home🏠")
        try:
            Option=int(input("Chose Option By Number 1️⃣ 0️⃣ :-"))
            if Option == 1:
    # ------------------------------------------------------------------
                while True:
                    try:
                        banner=pyfiglet.figlet_format("Chose an Option",font="Small")
                        print(colored(banner,"magenta",["bold"]))
                        print(colored("A:Add Products To Existing Category\n","blue"),colored("\nB:Create New Category With New Products\n","green"))
                        pick=input("Enter Option(A/B):-").strip().capitalize()  
                        if not pick:
                            print("Chose option (A/B)")
                        else:    
                            if pick == "A":
                                while True:
                                    show_products=store.keys()
                                    print(f"\nList of All current Categories-📃\n{list(show_products)}\n")
                                    cat_product=input("Enter Category Name✨:-").strip()
                                    search_cat=next((cat for cat in store if cat.casefold()== cat_product.casefold()),None)
                                    if search_cat is None:
                                        print("------Category is Note Found ....----------")
                                        continue
                                    else:
                                        if search_cat in store:    
                                            main=store[search_cat]
                                            for Splitting in main:
                                                print(Splitting)
                                            product=input("Add New Product🎮:-").capitalize().strip()
                                            if not product:
                                                print("----------------------Error:-   [Enter Product Name Proper]----------- ")
                                                continue
                                            price=positive_price_value("Enter Product Price💲:-")
                                            if not price :
                                                print("--------------Error: [Enter Price Proper---- Negative Value Not Excepted]--------------- ")
                                                continue
                                            p_type=input("Enter type or company specified/Add Multiple types or description by separate with comma.💠:-").strip().title()
                                            type_p=[type_product.strip().title() for type_product in p_type.split(",") if type_product.strip()]
                                            if not type_p:
                                                print("--------------Error:-  [Enter Proper Product Type or Other details]--------------")
                                                continue
                                            product_colors=input("Enter Product Colors Separate with comma,🔴🟠🟡🟢🔵🟣🟤⚫ :-").strip()
                                            colors=[color.strip().capitalize() for color in product_colors.split(",") if color.strip()]
                                            if not colors:
                                                print("------------Error:-  [Enter Proper Colors Series by Separate with comma or Single Color]-------------- ")
                                                continue
                                            p_quantity=positive_stock_value("Enter Stock Quantity♻:-")
                                            if not p_quantity:
                                                print("---------Error:- [Enter Proper Quantity Value -Negative Value Not Excepted]----------------")
                                                continue
                        
                                            spcasifaction={
                                        "Product_Name":product,
                                        "Price":float(price),
                                        "Color":colors,
                                        "Type": type_p ,
                                        "Stock_Quantity":p_quantity}                               
                                            existing_product = next(
                                                (
                                                    item
                                                    for item in store[search_cat]
                                                    if {
                                                        key: value
                                                        for key, value in item.items()
                                                        if key != "TID"
                                                    }
                                                    == spcasifaction
                                                ),
                                                None,
                                            )
                                            if existing_product is not None:
                                                print("----------❌ Product already exists!--------------")
                                            else:
                                                next_tid = max(
                                                    (item["TID"] for item in store[search_cat]),
                                                    default=0,
                                                ) + 1
                                                store[search_cat].append(
                                                    {"TID": next_tid, **spcasifaction}
                                                )
                                                save_products(store)
                                                print(
                                                    f"\n------------Product is Store Successfully--------------\n{main}"
                                                )
                                        else:
                                            print("-------------Category Not Found---------")            
                                            continue
                                    
                            elif pick == "B":
                                try:
                                    print("\n---------Category Not Exists---------\n")
                                    print("y:For Adding New Category\nn:Step Back")
                                    chose=input("Enter Option through (y/n):-")
                                    if not chose:
                                        print("\n-------------Enter the Valid option------------\n")
                                    else:    
                                        if chose == "y":    # Create a new category with its first product
                                            New_category=input("Enter Name For New Category:-").strip().capitalize()
                                            if not New_category:
                                                print("---------Error:-Enter Category Name Validly---------")
                                                
                                            else:    
                                                if any(
                                                    category.casefold()
                                                    == New_category.casefold()
                                                    for category in store
                                                ):
                                                    print("---------This Category is Already Exists--------------") 
                                                    break
                                                   
                                                new_product=input("Add New Product🎮:-").capitalize().strip()
                                                if not new_product:
                                                    print("----------------------Error:-   [Enter Product Name Proper]----------- ")
                                                    continue
                                                new_product_price=positive_price_value("Enter Product Price💲:-")
                                                if not new_product_price :
                                                    print("--------------Error: [Enter Price Proper---- Negative Value Not Excepted]--------------- ")
                                                    continue
                                                new_product_type=input("Enter type or company specified/Add Multiple types or description by separate with comma.💠:-").strip().title()
                                                type_p_new=[type_product.strip().title() for type_product in new_product_type.split(",") if type_product.strip()]
                                                if not type_p_new:
                                                    print("--------------Error:-  [Enter Proper Product Type or Other details]--------------")
                                                    continue
                                                new_product_colors=input("Enter Product Colors Separate with comma,🔴🟠🟡🟢🔵🟣🟤⚫ :-").strip()
                                                colors_new=[color.strip().capitalize() for color in new_product_colors.split(",") if color.strip()]
                                                if not colors_new:
                                                    print("------------Error:-  [Enter Proper Colors Series by Separate with comma or Single Color]-------------- ")
                                                    continue
                                                new_p_quantity=positive_stock_value("Enter Stock Quantity♻:-")
                                                if not new_p_quantity:
                                                    print("---------Error:- [Enter Proper Quantity Value -Negative Value Not Excepted]----------------")
                                                    continue
                            
                                                new_product_spcasifaction={
                                                "Product_Name":new_product,
                                                "Price":float(new_product_price),
                                                "Color":colors_new,
                                                "Type": type_p_new,
                                                "Stock_Quantity":new_p_quantity} 
        
                                                new_product_spcasifaction["TID"] = 1
                                                
                                                store[New_category] = [new_product_spcasifaction]
                                                save_products(store)
                                                print("------------✅ New category and product added!---------")
                                                print("\n--------Updated Store:------")
                                                print(store[New_category])
                                        elif chose == "n":
                                            print("\nStep Back--------------\n")
                                            break
                                        else:
                                            print("-------Enter (y/n)--------") 
                                except (ValueError,TypeError) as exception:
                                    print(f"---Error:{exception}")
                                except (KeyboardInterrupt,EOFError) :
                                    print(colored("----------\nHave A Good Day User😊\n--------","light_blue")) 
                            else:
                                print(colored("------------Chose Given Option-----------","red"))         
                    except (ValueError,TypeError) :
                        print(colored("---------Chose Option (A/B)..............","red"))                 
                    except InventoryStorageError as error:
                        print(colored(f"Inventory was changed in memory but could not be saved: {error}", "red"))
            # -----------------------------------------------------------------------------
            elif Option == 0 :
                print(colored("--------------The Program is Closed by User😊-------------","light_blue"))
                break
            else:
                print("Wrong Operation❌")    
        except (ValueError, TypeError) as prob:
            print(f"---------------Error :- {prob} -Enter Expected Value...----------------")  
        except (KeyboardInterrupt,EOFError):
            print(colored("----------The Program is Closed by User Pressing CTRL+C😊-------","light_blue"))   
            break   


# ---------------------------------------------------