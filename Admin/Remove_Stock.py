
import pyfiglet
from termcolor import colored
from Data import InventoryStorageError, save_products



# ---------------------------------------------------
def remove_item(remove):
    show= pyfiglet.figlet_format("Remove Section",font="small",)
    print(colored(show,"red",["bold"]))
    while True:
    # -----------------------
        print("1:Remove Product✂\n0:Back To Home🏠\n")
        try:
            Option=int(input("Enter Option By Number 1️⃣ 0️⃣ :-"))
             
            if Option == 1:    
                print("\nA:Delete The Whole Category\nB:Delete The Product From Category\n")
                Option_Second=input("Enter Option Through Alphabet🔤:-").strip().capitalize()  
                if Option_Second == "A":
                    for keys in remove:
                        print(keys,"\n")     
                    category_name=input("Add Category Name📥:-").strip()
                    if not category_name.isalpha():
                        print("-------------Enter Proper Category in INput....-----------")
                        continue
                    else:
                            
                        search_cat=next((
                        name for name in remove 
                        if name.casefold() == category_name.casefold()),None)
                    
                        if search_cat is None:
                            print("\n------------Category Not Found-❌---------------\n")
                            continue
                        else:
                            remove.pop(search_cat)
                            save_products(remove)
                            for key,value in remove.items():
                                print(f"\n Updated Data: {key,value}")
                                print(f"---------------- The Category {search_cat} Is Removed Sussesfully ✅--------------------")
                        
                elif Option_Second == "B":
                    for keys in remove:
                        print(f"Available Category:-  {keys}")     
                    category_name=input("Add Category Name📥:-").strip()
                    search_cat=next((
                        name for name in remove 
                        if name.casefold() == category_name.casefold()),None)
                    
                    if search_cat is None:
                        print("------------Category Not Found❌----------------")
                        continue
                    else:
                        for products in remove[search_cat]:
                            print(f"\nAvailable Products {products}\n")
                        try: 
                            found=False   
                            Product_tid=int(input("For Remove Product Enter Product TID🆔:- "))
                            for item in remove[search_cat]:
                                if item["TID"] == Product_tid:
                                    remove[search_cat].remove(item)
                                    save_products(remove)
                                    print(f"\n Category Updated:-{remove[search_cat]}\n")
                                    print(f"The Product- [{item['Product_Name']}] is Removed Successfully ✅")
                                        
                                    found=True
                                    break 
                            if not found:
                                print("\n------------Product not Exists❌------------------")
                        except ValueError:
                            print("\n-----------------Enter Valid value❌------------")               
                                                        
            elif Option == 0 :
                    print("\n------ Have A Good Day 😊/The program is closed By user....------")
                    break
            else:
                    print("------Wrong Operation❌-------")
        except  (ValueError,TypeError) as error :  
            print(f"-----------------Error:-{error}---Enter Correct Data..🚫.---------------")
        except InventoryStorageError as error:
            print(f"Inventory was changed in memory but could not be saved: {error}")
            
        except (KeyboardInterrupt,EOFError):
            print("-----------------You Press the Force Exit Key The program is closing🔄.....---------------")
            break  
              

