# ## Business Logic ---------------------------------------------------------------------
# ## This file stores functions that implement the business logic.
# ## 1) calculate_total: Takes in the number of adults and children and returns the total price. 
# ## Currently, it returns 0,0. Modify the code so that it returns the total price of the tickets. 
# ##
# ## 2) audio_guides: Takes in the number of items and return the total price.
# ## Currently, it returns 0. Modify the code so that it returns the total price according to the number of items. 
# ## ------------------------------------------------------------------------------------

# def calculate_total( adults, children ):
#     ADULT_PRICE = 10
#     CHILD_PRICE = 5
#     return 1, 1

# def audio_guides(items): 
#     PRICE_PER_ITEM = 3
#     return 0

# ## Make It Yours ---------------------------------------------------------------------
# ## You are now ready to design your own ticketing scheme 
# ## And modify the code so that the web application works according to your design. 
# ## ------------------------------------------------------------------------------------

## Business Logic ---------------------------------------------------------------------
## This file stores functions that implement the business logic.
#imported modules
import csv
import datetime

#Constants
prices = {"off-peak":{"adults":10,"children":5,"seniors":6}, "peak":{"adults":12,"children":6, "seniors":7}}
express_price = {"off-peak":8,"peak":12}
fam_saving = {"off-peak":5,"peak":6}
grp_thresh = 10
grp_rate = 0.15
max_wchairs_per_order = 2
payment_methods = ["Cash", "VISA Card", "PayNow", "PayLah", "Mastercard"] #Reina add/remove wtv u want
cashier_ids = {"Ishan" : "170105", "Jun Hao" : "030204", "Saisarvesh" : "180808", "Xixing" : "061106", "Xining": "221106"}
peak_days = [4,5,6] #numerical values for friday, saturday, sunday

sales_log_file = "sales_log.csv"
login_log_file = "login_log.csv"

"""order = {"adults" : na, "children": nc, "seniors": ns,
"Expresspass": True/False, "wchair":nw}"""
#Functions

def count_family_bundles(paying_adults, children):
    return min(paying_adults//2, children//2)

def validate_order(order):
    error =[]
    if order["adults"]== 0 and order["children"] == 0 and order["seniors"] == 0:
        error.append("Error: No visitor inputted")
    if order["adults"] + order["seniors"] == 0 and order["children"]>0:
        error.append("Error: No unaccompanied children can enter")
    if order["wchair"] > order["adults"] + order["seniors"] + order["children"]:
        error.append("Error: number of wheelchairs exceed total number of tickets")
    if order["wchair"] > max_wchairs_per_order :
        error.append("Error: Max wheelchair per order limit exceeded")
    if error == []:
        return "Valid order" #placeholder for function to move on to payment screen
