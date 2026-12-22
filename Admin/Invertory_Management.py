import pyfiglet
from termcolor import colored
from Data import all_products
from Product_Access import access_products
from Add_Stock import Add_Items
from Remove_Stock import remove_item
from Edit_Stock import edit
# ------------------------
# -----------------------------------------------------------------------------------------------------------------------------------------------------------------
# -------------------------------------------------------------------------------------------------------------------------------------------------------------------
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
def menu():
    show= pyfiglet.figlet_format("Inventory Management",font="small",)
    print(colored(show,"green",["bold"]))
    while True:
        print(f"A:Access Product\nB:Add New Stock\nC:Remove Stock\nD:Edit Stock\nE:Exit")
        Options=input("Enter Option By Alphabet:-").strip().capitalize()
        if Options == "A":
            access_products(all_products)
        elif Options == "B":
            Add_Items(all_products)
        elif Options == "C":
            remove_item(all_products)
        elif Options == "D":
            edit(all_products)
        elif Options == "E":
            break                 
        else:
            print("----------Enter Correct Option----------")
        
    
menu()
