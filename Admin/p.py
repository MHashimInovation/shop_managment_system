import json
# # Creating a Python dictionary

# student = {
#     "name": "Hashim",
#     "age": 20,
#     "course": "Python Development",
#     "skills": ["Python", "HTML", "SQL"],
#     "is_active": True,
#     "salary": None
# }

# print(type(student))
# print(student)
# convert=json.dumps(student,sort_keys=False)
# print(convert[1])
# print(type(convert))
# print(convert)
# reconvert=json.loads(convert)
# print(type(reconvert))
# print(reconvert)

# jason_string="""
# {

# }
# """
# print(type(jason_string),"\n",jason_string)
# convert=json.loads(jason_string)
# print(type(convert),"\n",convert)
# inventory={
#  "product id":10,    
# "product name":"Keyboard",
# "product price": 100,
# "stock":30,
# "available":True,
# "category":["mechanical","normal","advance"]
# }
# with open("store_inventory.json","w") as file:
#     json.dump(inventory,file,indent=4) 

  

# normal use of open with write
# w=open("stor","w") 
# write=w.write("hay handsome")
# # normal use of open with append
# a=open("stor","a")
# append=a.write("\n your so so cute")

# # normal use of open wit exclusive creation
# new=open("hashim","w")
# write=new.write("lets go")
# # normal use of open 
# check=open("stor","r") 
# read=check.read()
# print(read)

# with open("store_inventory.json","r") as read:
#     view=json.load(read)
#     print(view)
def student_status(name, attendance, marks):

    if attendance < 75 and marks < 50:
        status = "At Risk"
    elif attendance >= 75 and marks >= 70:
        status = "Excellent"
    else:
        status = "Average"
               

    return f"{name} | Attendance: {attendance}% | Marks: {marks} | Status: {status}"


# Realistic Records (Different Parameters)
students = [
    ("Ali", 80, 75),
    ("Sara", 90, 88),
    ("Usman", 60, 45),
    ("Ayesha", 85, 92),
    ("Bilal", 70, 55)
]

# Process all students
a1=0
b1=0
c=0
for s in students:

    execute=student_status(s[0], s[1], s[2])
    if execute.endswith("Excellent"):
        a1+=1
    elif execute.endswith("Average"):
        b1+=1
    elif execute.endswith("At Risk"):
        c+=1
    else:
        print("No data")
    print(execute)
print(f"Excellent Comes {a1} Times And ---- Average Comes {b1} Times And ----- At Risk Comes {c} Times")           
       


  