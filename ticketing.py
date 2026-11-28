#imported modules
import datetime

#Constants

prices = {"off-peak":{"adults":10,"children":5,"seniors":6}, "peak":{"adults":12,"children":6, "seniors":7}}
express_price = {"off-peak":8,"peak":12}
fam_saving = {"off-peak":5,"peak":6}
grp_thresh = 10
grp_rate = 0.15
max_wchairs_per_order = 2
payment_methods = ["Cash", "VISA Card", "PayNow", "PayLah", "Mastercard"] #Reina add/remove wtv u want
# cashier_ids = {"Ishan" : "170105", "Jun Hao" : "030204", "Saisarvesh" : "180808", "Xixing" : "061106", "Xining": "221106"}
peak_days = [4,5,6] #numerical values for friday, saturday, sunday


"""order = {"adults" : na, "children": nc, "seniors": ns,
"Expresspass": True/False, "wchair":nw}"""
# #Login Functions - Page 1
# def check_login(cashier_id,pin):
#     return cashier_id in cashier_ids and cashier_ids[cashier_id] == pin

#Ticket type = offpeak/peak
def get_ticket_type(visit_date):
    if visit_date.weekday() in peak_days:
        return "peak", "Peak weekday"
    return "off-peak","Regular Day"

#Validation

def validate_order(order):
    error =[]
    if order["adults"]== 0 and order["children"] == 0 and order["seniors"] == 0:
        error.append("Error: No visitor inputted")
    if order["adults"] + order["seniors"] == 0 and order["children"]>0:
        error.append("Error: No unaccompanied children can enter")
    if order["wheelchairs"] > order["adults"] + order["seniors"] + order["children"]:
        error.append("Error: number of wheelchairs exceed total number of tickets")
    if order["wheelchairs"] > max_wchairs_per_order :
        error.append("Error: Max wheelchair per order limit exceeded")
    return error #placeholder for function to move on to payment screen
#Price calucations
def calculate_price(order, ticket_type):
    lines=[]
    tickets_subtotal = 0
    express_cost = 0

    for category in ["adults", "children", "seniors"]:
        quantity = order[category]
        if quantity>0:
            unit_price = prices[ticket_type][category]
            line_cost = quantity * unit_price
            lines.append((category.title(), quantity, unit_price,line_cost))
            tickets_subtotal+=line_cost
#Express passes charged per adult/senior
    if order["express"]:
        paying_visitors = order["adults"] + order["seniors"]
        express_cost = paying_visitors * express_price[ticket_type]
        if paying_visitors>0:
            lines.append(("Express Pass", paying_visitors, express_price[ticket_type], express_cost))
    if order["wheelchairs"]>0:
        lines.append(("Wheelchair", order["wheelchairs"], 0,0))
    return lines, tickets_subtotal, express_cost

#Discount Functions
def count_family_bundles(paying_adults, children):
    return min(paying_adults//2, children//2)
def find_eligible_discount(order,ticket_subtotal,ticket_type):
    eligible = {}
    total_people = (order["adults"]+order["children"]+order["seniors"])
    paying_adults = order["adults"] + order["seniors"]
    bundles = count_family_bundles(paying_adults, order["children"])
    if bundles > 0:
        eligible["Family"] = bundles * fam_saving[ticket_type]
    if total_people>= grp_thresh:
        eligible["Group"] = round(ticket_subtotal * grp_rate, 2)
    return eligible
def best_discount(eligible):
    best_name = "None"
    best_amount = 0
    for name,amount in eligible.items():
        if amount > best_amount:
            best_name = name
            best_amount = amount
    return best_name, best_amount

#Receipt Functions
def build_receipt(ticket_type, reason, lines, tickets_subtotal, express_cost, eligible, discount_name, discount_amount):
    base_total = tickets_subtotal + express_cost
    final_total = base_total - discount_amount

    return {"ticket_type": ticket_type,"reason": reason,"lines": lines,"tickets_subtotal": tickets_subtotal,"express_cost": express_cost,"base_total": base_total,"eligible": eligible,"discount_name": discount_name,"discount_amount": discount_amount,"final_total": final_total}
def calculate_order(order):
    errors = validate_order(order)
    # if errors:
    #     return None, errors

    ticket_type, reason = get_ticket_type(order["visit_date"])
    lines, ticket_subtotal, express_cost = calculate_price(order,ticket_type)
    eligible = find_eligible_discount(order, ticket_subtotal, ticket_type)
    discount_name, discount_amount = best_discount(eligible)
    receipt = build_receipt(ticket_type,reason,lines,ticket_subtotal, express_cost, eligible, discount_name, discount_amount)
    return receipt, errors
            