"""Pure backend financial math and chart-prep interface stubs for Penny.

This module defines the function signatures and docstrings for filtering
transactions, calculating dashboard KPIs, evaluating budgets and savings goals,
projecting recurring cash flow, and preparing data series for matplotlib charts.
All functions are pure and perform no file I/O or UI rendering.
"""

from typing import Any


# ---------------------------------------------------------------------------
# Filtering & Grouping
# ---------------------------------------------------------------------------


def filter_transactions_by_month(transactions,year_month):
    result = []
    for transcation in transactions:
        if transcation["date"].startswith(year_month):
            result.append(transcation)
    return result               #e.g, year_month = "2026-11"

def filter_transactions_by_type(transactions,tx_type):
    result = []
    for transaction in transactions:
        if transaction["type"]== tx_type:
            result.append(transaction)
    return result               #e.g, tx_type = "income"

def get_recent_transactions(transactions,limit=5):
    sorted_transactions= sorted(transactions,key=lambda transaction:transaction["date"],reverse=True )
    return sorted_transactions[:limit]


# ---------------------------------------------------------------------------
# KPI & Cash-Flow Totals
# ---------------------------------------------------------------------------

def calculate_total_income(transactions):
    total = 0
    for transaction in transactions:
        if transaction["type"]=="income":
            total += transaction["amount"]
    return round(total,2)

def calculate_total_expenses(transactions):
    total = 0
    for transaction in transactions:
        if transaction["type"]== "expense":
            total += transaction["amount"]
    return round(total,2)

def calculate_net_cash_flow(transactions):
    total_income = calculate_total_income(transactions)
    total_expenses = calculate_total_expenses(transactions)
    return round(total_income-total_expenses,2)

def calculate_current_balance(initial_balance,transactions):
    total_income = calculate_total_income(transactions)
    total_expenses = calculate_total_expenses(transactions)
    return round(initial_balance + total_income - total_expenses,2)

def calculate_savings_rate(transactions):
    total_income = calculate_total_income(transactions)
    total_expenses = calculate_total_expenses(transactions)

    if total_income == 0:
        return 0.0

    savings_rate = ((total_income-total_expenses)/total_income)*100
    return round(savings_rate,2)

# ---------------------------------------------------------------------------
# Chart Data Preparation (for matplotlib)
# ---------------------------------------------------------------------------


def group_expenses_by_category(transactions):
    category_totals = {}

    for transaction in transactions:
        if transaction["type"]== "expense":
            category = transaction["category"]
            amount = transaction["amount"]
            if category not in category_totals:
                category_totals[category] = 0
            category_totals[category] += amount
        
    sorted_categories = sorted(category_totals.items(),key = lambda item: item[1],reverse=True)
    result = {}
    for category, total in sorted_categories:
        result[category] = round(total,2)
    return result



def get_category_percentages(transactions):
    total_expenses = calculate_total_expenses(transactions)
    if total_expenses == 0:
        return {}
    category_totals = group_expenses_by_category(transactions)
    result = {}
    for category, total in category_totals.items():
        percentage = (total/total_expenses)*100
        result[category] = round(percentage, 2)
    return result

def get_monthly_cash_flow_series(transactions,months):
    result = {
        "months":[],
        "income":[],
        "expenses":[],
        "net":[]
    }
    for month in months:
        monthly_transactions = filter_transactions_by_month(transactions,month)
        income = calculate_total_income(monthly_transactions)
        expenses = calculate_total_expenses(monthly_transactions)
        net = income - expenses
        result["months"].append(month)
        result["income"].append(income)
        result["expenses"].append(expenses)
        result["net"].append(round(net,2))
    return result


# ---------------------------------------------------------------------------
# Budgets & Variance
# ---------------------------------------------------------------------------


def calculate_budget_status(transactions, budgets):

    monthly_budget = budgets.get("monthly_budget", 0.0)

    total_expenses = 0.0

    for transaction in transactions:
        if transaction.get("type") == "expense":
            total_expenses += transaction.get("amount", 0.0)

    remaining = monthly_budget - total_expenses

    if monthly_budget == 0:
        percent_used = 0.0
    else:
        percent_used = (total_expenses / monthly_budget) * 100

    is_over_budget = total_expenses > monthly_budget

    return {
        "limit": round(monthly_budget, 2),
        "spent": round(total_expenses, 2),
        "remaining": round(remaining, 2),
        "percent_used": round(percent_used, 2),
        "is_over_budget": is_over_budget
    }


def calculate_category_budget_breakdown(transactions, budgets):

    category_budgets = budgets.get("categories", {})

    category_spending = {}

    for transaction in transactions:

        if transaction.get("type") == "expense":

            category = transaction.get("category")
            amount = transaction.get("amount", 0.0)

            if category is not None:
                category_spending[category] = (
                    category_spending.get(category, 0.0) + amount
                )

    breakdown = []

    for category, limit in category_budgets.items():

        spent = category_spending.get(category, 0.0)

        remaining = limit - spent

        if limit == 0:
            percent_used = 0.0
        else:
            percent_used = (spent / limit) * 100

        breakdown.append({
            "category": category,
            "limit": round(limit, 2),
            "spent": round(spent, 2),
            "remaining": round(remaining, 2),
            "percent_used": round(percent_used, 2)
        })

    return breakdown



# ---------------------------------------------------------------------------
# Savings Goals
# ---------------------------------------------------------------------------



def calculate_goal_progress(goal):

    goal_id = goal["id"]
    goal_name = goal["name"]

    current_amount = goal["current_amount"]
    target_amount = goal["target_amount"]

    remaining = max(0.0, target_amount - current_amount)

    if target_amount == 0:
        percent_complete = 0.0
    else:
        percent_complete = min(
            100.0,
            (current_amount / target_amount) * 100
        )

    is_completed = current_amount >= target_amount

    return {
        "id": goal_id,
        "name": goal_name,
        "current_amount": round(current_amount, 2),
        "target_amount": round(target_amount, 2),
        "remaining": round(remaining, 2),
        "percent_complete": round(percent_complete, 2),
        "is_completed": is_completed
    }



def summarize_all_goals(goals):

    total_saved = 0.0
    total_target = 0.0

    for goal in goals:

        total_saved += goal["current_amount"]
        total_target += goal["target_amount"]

    if total_target == 0:
        overall_percent = 0.0
    else:
        overall_percent = (total_saved / total_target) * 100

    return {
        "total_saved": round(total_saved, 2),
        "total_target": round(total_target, 2),
        "overall_percent": round(overall_percent, 2)
    }


# ---------------------------------------------------------------------------
# Recurring Projections
# ---------------------------------------------------------------------------


def calculate_monthly_recurring_totals(recurring_items):

    monthly_recurring_income = 0.0
    monthly_recurring_expenses = 0.0

    for item in recurring_items:

        if item.get("active") == True:

            amount = item.get("amount", 0.0)
            frequency = item.get("frequency")

            if frequency == "weekly":
                monthly_amount = amount * 4.33

            elif frequency == "biweekly":
                monthly_amount = amount * 2.17

            elif frequency == "monthly":
                monthly_amount = amount

            elif frequency == "yearly":
                monthly_amount = amount / 12

            else:
                continue

            if item.get("type") == "income":
                monthly_recurring_income += monthly_amount

            elif item.get("type") == "expense":
                monthly_recurring_expenses += monthly_amount

    net_recurring = (
        monthly_recurring_income - monthly_recurring_expenses
    )

    return {
        "monthly_recurring_income": round(monthly_recurring_income, 2),
        "monthly_recurring_expenses": round(monthly_recurring_expenses, 2),
        "net_recurring": round(net_recurring, 2)
    }

if __name__ == "__main__":
    print(filter_transactions_by_month([
  {
    "id": "tx_0001",
    "merchant": "MakerXSpace",
    "category": "Salary",
    "date": "26-11-30",
    "amount": 500000,
    "type": "income"
  }
],"2026-11"))