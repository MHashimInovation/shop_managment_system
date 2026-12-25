# All imports functions and libraries which is required for this phase
# ---------------------------------------------
import pyfiglet
from termcolor import colored                 
from Data import all_products
from Data import InventoryStorageError, save_products
from Positive_V_F import positive_price_value
from Positive_V_F import positive_stock_value
# -----------------------------------------



# --------------------------------------------------------------------------------------------------------------------
# This is function which is used for edits names and quantities of products and categories
# --------------------------------------------------------------------------------------------------------------------
def edit(data):
    # starting banner
# --------------------------------------------------------------------------------------------------------------------    
    show= pyfiglet.figlet_format("Edit Product",font="small",)
    print(colored(show,"cyan",["bold"]))    
# --------------------------------------------------------------------------------------------------------------------    
    while True:
        try:
            print(f"A:Edit Category Name\nB:Edit Category Products\nC:Exit")
            chose=input("Enter Option By Alphabet:-").strip().capitalize()
# --------------------------------------------------------------------------------------------------------------------
# this is for change names of categories
# --------------------------------------------------------------------------------------------------------------------
            
            if chose == "A":
                while True:
                    print("\n----------------Enter C for exit-----\n")
                    for cat,val in data.items():
                        print(f"\n{cat}\n")
                    select_cat=input("Enter Category Name to edit:-").capitalize().strip()    
                    if not select_cat:
                        print("----------------Enter Valid Exits Name------------")
                    elif select_cat == "C":
                        break    
                    else: 
                        valid=next((cat for cat in data if cat.casefold()== select_cat.casefold()),None)
                        if valid is None:
                            print("---------Category not found-------------")
                        else:
                            while True:
                                print("\n----------------Enter C for exit-----\n")
                                updated_cat=input("Enter new name :-").strip().capitalize()
                                if not updated_cat:
                                    print("------------Enter Valid Name-----------------")
                                elif updated_cat == "C":
                                    break    
                                else: 
                                    check_availability=next((k for k in data if k.casefold()== updated_cat.casefold()),None)  
                                    if check_availability is  None:
                                        data[updated_cat]=data.pop(valid)
                                        save_products(data)
                                        print(f"\n{data.keys()}\n------Operation is successful----\n")
                                        break    
                                    else:   
                                        print("-------The name is exits already-----------")
# -----------------------------------------------------------------------------------------------------------------------------------------      
# THIS FOR CHANGE THE PRODUCT OF CATEGORY CHANGE THIS NAME SPCASIFACTION PRICE QUANTITY
                #   -0-
#------------------------------------------------------------------------------------------------------------------------------------------------                
            elif chose =="B":
                while True:
                    print("\n----------------Enter C for exit-----\n")
                    for category,value in data.items():
                        print(f"\n{category}\n")
                    select_cat_=input("Enter Category Name to edit:-").capitalize().strip()    
                    if not select_cat_:
                        print("----------------Enter Valid Exits Name------------")
                    elif select_cat_ == "C":
                        break    
                    else:                         
                        validation=next((cat for cat in data if cat.casefold()== select_cat_.casefold()),None)
                        if validation is None:
                            print("---------Category not found-------------")       
                        else:
                            while True:
                                print("\n----------------Enter C for exit--------------\n")
                                product_names=[product["Product_Name"] for product in data[validation] ]
                                print(product_names)
                                chose_product=input("Enter Product you want to customize:-").strip().capitalize()
                                if chose_product== "C":
                                    break
                                validate_chose_product=next((product for product in data[validation] if product["Product_Name"].casefold() == chose_product.casefold() ),None)
                                if validate_chose_product is None:
                                    print("       \n----------Product is not exits..----------\n       ")
    
                                else:
                                # ---------------------------------------------------------|    
                                    num=0                                                 #|  
                                    for key,vaLues in validate_chose_product.items():     #|  
                                        print(f"\n{num}:-{key}:{vaLues}\n")                   #| 
                                        num+=1                                            #| 
                                #------------------------------------------ --------------------------------------------------------#|
    #--------------------------------------------------------------------------- -----------------------------------------------------------------------------------------
                                    while True:
                                        print(f"\n\n-------------------------------------------------------\n\nY:Continue To Changes\nC:Step Back\n")
                                        yc=input("Enter Option:").strip().capitalize()
                                        if yc =="Y":     
                                            print("\nA:Product Name\nB:Price\nC:Colors\nD:Type/Specification\nE:Stock\n")
                                            while True:
                                                print("----------------------\nFor Exit Press (CTRL + C)-----------------------\n")
                                                customize_q_q=input("\nENTER THE NAME OF SECTION YOU WANT TO CHANGE:-").strip().capitalize()
                                                if customize_q_q == "A":
                                                    pn="Product_Name"
                                                    check_pn=next((p_n for p_n in validate_chose_product if p_n.casefold() == pn.casefold() ),None)
                                                    if check_pn is not None:
                                                        new_pn=input("ENTER NEW NAME OF PRODUCT:-")
                                                        if not new_pn:
                                                            print("----------Enter Correct Value-----------")
                                                        else:    
                                                            validate_chose_product[check_pn]=new_pn
                                                            save_products(data)
                                                            print("The Value is Updated Successfully...","\n",validate_chose_product)
                                                    else:
                                                        print("-----------------Section is not available--------------")    
                                                elif customize_q_q == "B":
                                                    pp="Price"
                                                    check_pp=next((p_p for p_p in validate_chose_product if p_p.casefold() == pp.casefold() ),None)
                                                    if check_pp is not None:
                                                        new_pp=positive_price_value("ENTER NEW PRICE OF PRODUCT:-")
                                                        if not new_pp:
                                                            print("\n------------Enter Correct Price---------\n")
                                                        else:
                                                            validate_chose_product[check_pp]=new_pp
                                                            save_products(data)
                                                            print("\n---------------------The Value is Updated Successfully---------------","\n",validate_chose_product)
                                                elif customize_q_q == "C":
                                                    pc="Color"
                                                    check_pc=next((p_c for p_c in validate_chose_product if p_c.casefold() == pc.casefold() ),None)
                                                    if check_pc is not None:
                                                        new_pc=input("ENTER NEW COLOR OF PRODUCT SEPARATE WITH COMMA(,):-")
                                                        Colors=[color.strip().capitalize() for color in new_pc.split(",") if color.strip() ]
                                                        if not Colors:
                                                            print("\n----------Enter Correct Value-----------\n")
                                                        else:    
                                                            validate_chose_product[check_pc]=Colors
                                                            save_products(data)
                                                            print("The Value is Updated Successfully...","\n",validate_chose_product)
                                                    else:
                                                        print("\n-----------------Section is not available--------------\n")                                          
                                                elif customize_q_q == "D":
                                                    pts="Type"
                                                    check_pts=next((p_ts for p_ts in validate_chose_product if p_ts.casefold() == pts.casefold() ),None)
                                                    if check_pts is not None:
                                                        new_pts=input("ENTER NEW TYPE/SPECIFICATION OF PRODUCT SEPARATE WITH COMMA(,):-")
                                                        Npts=[ts.strip().capitalize() for ts in new_pts.split(",") if ts.strip() ]
                                                        if not Npts:
                                                            print("\n----------Enter Correct Value-----------\n")
                                                        else:    
                                                            validate_chose_product[check_pts]=Npts
                                                            save_products(data)
                                                            print("The Value is Updated Successfully...","\n",validate_chose_product)
                                                    else:
                                                        print("\n-----------------Section is not available--------------\n")                                           
                                                elif customize_q_q == "E":
                                                    psq="Stock_Quantity"
                                                    check_psq=next((p_sq for p_sq in validate_chose_product if p_sq.casefold() == psq.casefold() ),None)
                                                    if check_psq is not None:
                                                        new_psq=positive_stock_value("ENTER NEW STOCK QUANTITY OF PRODUCT:-")
                                                        if not new_psq:
                                                            print("\n------------Enter Correct Price---------\n")
                                                        else:
                                                            validate_chose_product[check_psq]=new_psq
                                                            save_products(data)
                                                            print(f"\n{validate_chose_product}\n")
                                                            print("\n---------------------The Value is Updated Successfully---------------\n")                                                          
                                                else:
                                                    print("\n--------------------Enter Valid Value---------------\n") 
                                        elif yc == "C":
                                            break               
                                        else:
                                            print("\n------------------Enter Correct Option--------------------\n")                          
# ----------------------------------------------------------------------------------------------------------------------------------------------------                            
            elif chose == "C":
                break
                            
        except (EOFError,KeyboardInterrupt) :
            print("\n-----Instant Closed Key is Pressed Enter Write Key to Closed Application-----------\n")        
        except InventoryStorageError as error:
            print(f"Product changes are in memory but could not be saved: {error}")
    
    
    
 