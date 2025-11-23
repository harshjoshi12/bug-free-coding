#!/usr/bin/env python3
"""
Smart Expense Tracker with Budget Alerts and Visualizations
A comprehensive personal finance management tool
"""

import json
import os
from datetime import datetime, timedelta
from collections import defaultdict
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import sys

class ExpenseTracker:
    def __init__(self, data_file='expenses.json'):
        self.data_file = data_file
        self.expenses = self.load_expenses()
        self.categories = ['Food', 'Transport', 'Entertainment', 'Shopping', 'Bills', 'Health', 'Education', 'Other']
        
    def load_expenses(self):
        """Load expenses from JSON file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_expenses(self):
        """Save expenses to JSON file"""
        with open(self.data_file, 'w') as f:
            json.dump(self.expenses, f, indent=2)
    
    def add_expense(self, amount, category, description=""):
        """Add a new expense"""
        if category not in self.categories:
            category = 'Other'
        
        expense = {
            'id': len(self.expenses) + 1,
            'amount': float(amount),
            'category': category,
            'description': description,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        self.expenses.append(expense)
        self.save_expenses()
        print(f"✓ Expense of ${amount:.2f} added to {category}")
        return expense
    
    def view_expenses(self, days=None, category=None):
        """View expenses with optional filters"""
        filtered = self.expenses.copy()
        
        if days:
            cutoff_date = datetime.now() - timedelta(days=days)
            filtered = [e for e in filtered if datetime.strptime(e['date'], '%Y-%m-%d %H:%M:%S') >= cutoff_date]
        
        if category:
            filtered = [e for e in filtered if e['category'] == category]
        
        if not filtered:
            print("No expenses found.")
            return []
        
        print(f"\n{'ID':<5} {'Date':<20} {'Category':<15} {'Amount':<10} {'Description'}")
        print("-" * 80)
        for exp in filtered:
            print(f"{exp['id']:<5} {exp['date']:<20} {exp['category']:<15} ${exp['amount']:<9.2f} {exp['description']}")
        
        total = sum(e['amount'] for e in filtered)
        print("-" * 80)
        print(f"{'Total':<5} {'':<20} {'':<15} ${total:<9.2f}")
        return filtered
    
    def delete_expense(self, expense_id):
        """Delete an expense by ID"""
        original_count = len(self.expenses)
        self.expenses = [e for e in self.expenses if e['id'] != expense_id]
        
        if len(self.expenses) < original_count:
            # Reassign IDs
            for i, exp in enumerate(self.expenses, 1):
                exp['id'] = i
            self.save_expenses()
            print(f"✓ Expense {expense_id} deleted successfully")
            return True
        else:
            print(f"✗ Expense {expense_id} not found")
            return False
    
    def get_statistics(self, days=30):
        """Get spending statistics"""
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_expenses = [e for e in self.expenses 
                          if datetime.strptime(e['date'], '%Y-%m-%d %H:%M:%S') >= cutoff_date]
        
        if not recent_expenses:
            print(f"\nNo expenses in the last {days} days.")
            return None
        
        total = sum(e['amount'] for e in recent_expenses)
        avg_daily = total / days
        category_totals = defaultdict(float)
        
        for exp in recent_expenses:
            category_totals[exp['category']] += exp['amount']
        
        print(f"\n📊 Statistics for last {days} days:")
        print("=" * 50)
        print(f"Total Spent: ${total:.2f}")
        print(f"Average Daily: ${avg_daily:.2f}")
        print(f"Number of Transactions: {len(recent_expenses)}")
        print("\nBy Category:")
        for cat, amount in sorted(category_totals.items(), key=lambda x: x[1], reverse=True):
            percentage = (amount / total) * 100
            print(f"  {cat:<15} ${amount:>8.2f} ({percentage:>5.1f}%)")
        
        return {
            'total': total,
            'avg_daily': avg_daily,
            'category_totals': dict(category_totals),
            'count': len(recent_expenses)
        }
    
    def set_budget(self, category, amount):
        """Set a monthly budget for a category"""
        budget_file = 'budgets.json'
        budgets = {}
        if os.path.exists(budget_file):
            with open(budget_file, 'r') as f:
                budgets = json.load(f)
        
        budgets[category] = float(amount)
        
        with open(budget_file, 'w') as f:
            json.dump(budgets, f, indent=2)
        
        print(f"✓ Budget set for {category}: ${amount:.2f}/month")
    
    def check_budgets(self):
        """Check if any budgets are exceeded"""
        budget_file = 'budgets.json'
        if not os.path.exists(budget_file):
            print("No budgets set. Use 'set-budget' to create one.")
            return
        
        with open(budget_file, 'r') as f:
            budgets = json.load(f)
        
        # Get current month expenses
        now = datetime.now()
        month_start = datetime(now.year, now.month, 1)
        month_expenses = [e for e in self.expenses 
                         if datetime.strptime(e['date'], '%Y-%m-%d %H:%M:%S') >= month_start]
        
        category_totals = defaultdict(float)
        for exp in month_expenses:
            category_totals[exp['category']] += exp['amount']
        
        print("\n💰 Budget Status:")
        print("=" * 50)
        alerts = []
        for category, budget in budgets.items():
            spent = category_totals.get(category, 0)
            remaining = budget - spent
            percentage = (spent / budget) * 100 if budget > 0 else 0
            
            status = "✓" if spent <= budget else "⚠"
            print(f"{status} {category:<15} Budget: ${budget:>8.2f} | Spent: ${spent:>8.2f} | Remaining: ${remaining:>8.2f} ({percentage:>5.1f}%)")
            
            if spent > budget:
                alerts.append(f"⚠️  {category} budget exceeded by ${spent - budget:.2f}!")
            elif percentage >= 80:
                alerts.append(f"⚠️  {category} budget is {percentage:.1f}% used!")
        
        if alerts:
            print("\n🚨 Alerts:")
            for alert in alerts:
                print(f"  {alert}")
        else:
            print("\n✓ All budgets are within limits!")
    
    def visualize_expenses(self, days=30):
        """Create visualizations of expenses"""
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_expenses = [e for e in self.expenses 
                          if datetime.strptime(e['date'], '%Y-%m-%d %H:%M:%S') >= cutoff_date]
        
        if not recent_expenses:
            print(f"No expenses to visualize in the last {days} days.")
            return
        
        # Prepare data
        category_totals = defaultdict(float)
        daily_totals = defaultdict(float)
        
        for exp in recent_expenses:
            category_totals[exp['category']] += exp['amount']
            date = exp['date'].split()[0]  # Get just the date part
            daily_totals[date] += exp['amount']
        
        # Create figure with subplots
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Pie chart for categories
        categories = list(category_totals.keys())
        amounts = list(category_totals.values())
        colors = plt.cm.Set3(range(len(categories)))
        
        ax1.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90, colors=colors)
        ax1.set_title(f'Expenses by Category (Last {days} days)', fontsize=14, fontweight='bold')
        
        # Line chart for daily spending
        dates = sorted(daily_totals.keys())
        daily_amounts = [daily_totals[d] for d in dates]
        
        ax2.plot(range(len(dates)), daily_amounts, marker='o', linewidth=2, markersize=6)
        ax2.set_title(f'Daily Spending Trend (Last {days} days)', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Days')
        ax2.set_ylabel('Amount ($)')
        ax2.grid(True, alpha=0.3)
        
        # Rotate x-axis labels if too many
        if len(dates) > 10:
            step = len(dates) // 10
            ax2.set_xticks(range(0, len(dates), step))
            ax2.set_xticklabels([dates[i] for i in range(0, len(dates), step)], rotation=45)
        else:
            ax2.set_xticks(range(len(dates)))
            ax2.set_xticklabels(dates, rotation=45)
        
        plt.tight_layout()
        filename = f'expense_chart_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        print(f"\n📈 Visualization saved as '{filename}'")
        plt.show()
    
    def export_report(self, filename='expense_report.txt'):
        """Export a detailed report to a text file"""
        with open(filename, 'w') as f:
            f.write("=" * 60 + "\n")
            f.write("EXPENSE TRACKER REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            
            # All expenses
            f.write("ALL EXPENSES:\n")
            f.write("-" * 60 + "\n")
            total = 0
            for exp in self.expenses:
                f.write(f"ID: {exp['id']} | {exp['date']} | {exp['category']:<15} | ${exp['amount']:>8.2f} | {exp['description']}\n")
                total += exp['amount']
            f.write(f"\nTotal: ${total:.2f}\n\n")
            
            # Statistics
            stats = self.get_statistics(30)
            if stats:
                f.write("\n30-DAY STATISTICS:\n")
                f.write("-" * 60 + "\n")
                f.write(f"Total: ${stats['total']:.2f}\n")
                f.write(f"Average Daily: ${stats['avg_daily']:.2f}\n")
                f.write(f"Transactions: {stats['count']}\n")
        
        print(f"✓ Report exported to '{filename}'")


def print_menu():
    """Print the main menu"""
    print("\n" + "=" * 60)
    print("💰 SMART EXPENSE TRACKER")
    print("=" * 60)
    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. View Recent Expenses (last N days)")
    print("4. View Expenses by Category")
    print("5. Delete Expense")
    print("6. View Statistics")
    print("7. Set Budget")
    print("8. Check Budget Status")
    print("9. Visualize Expenses")
    print("10. Export Report")
    print("11. Exit")
    print("=" * 60)


def main():
    tracker = ExpenseTracker()
    
    print("Welcome to Smart Expense Tracker! 💰")
    print("Track your expenses, set budgets, and visualize your spending habits.")
    
    while True:
        print_menu()
        choice = input("\nEnter your choice (1-11): ").strip()
        
        if choice == '1':
            print("\nCategories:", ', '.join(tracker.categories))
            amount = input("Enter amount: $")
            category = input("Enter category: ").strip().title()
            description = input("Enter description (optional): ").strip()
            try:
                tracker.add_expense(amount, category, description)
            except ValueError:
                print("✗ Invalid amount. Please enter a number.")
        
        elif choice == '2':
            tracker.view_expenses()
        
        elif choice == '3':
            try:
                days = int(input("Enter number of days: "))
                tracker.view_expenses(days=days)
            except ValueError:
                print("✗ Invalid input. Please enter a number.")
        
        elif choice == '4':
            print("\nCategories:", ', '.join(tracker.categories))
            category = input("Enter category: ").strip().title()
            tracker.view_expenses(category=category)
        
        elif choice == '5':
            tracker.view_expenses()
            try:
                expense_id = int(input("\nEnter expense ID to delete: "))
                tracker.delete_expense(expense_id)
            except ValueError:
                print("✗ Invalid input. Please enter a number.")
        
        elif choice == '6':
            try:
                days = input("Enter number of days (default 30): ").strip()
                days = int(days) if days else 30
                tracker.get_statistics(days)
            except ValueError:
                print("✗ Invalid input. Please enter a number.")
        
        elif choice == '7':
            print("\nCategories:", ', '.join(tracker.categories))
            category = input("Enter category: ").strip().title()
            try:
                amount = float(input("Enter monthly budget amount: $"))
                tracker.set_budget(category, amount)
            except ValueError:
                print("✗ Invalid amount. Please enter a number.")
        
        elif choice == '8':
            tracker.check_budgets()
        
        elif choice == '9':
            try:
                days = input("Enter number of days (default 30): ").strip()
                days = int(days) if days else 30
                tracker.visualize_expenses(days)
            except ValueError:
                print("✗ Invalid input. Please enter a number.")
        
        elif choice == '10':
            filename = input("Enter filename (default: expense_report.txt): ").strip()
            filename = filename if filename else 'expense_report.txt'
            tracker.export_report(filename)
        
        elif choice == '11':
            print("\nThank you for using Smart Expense Tracker! 👋")
            break
        
        else:
            print("✗ Invalid choice. Please enter a number between 1-11.")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted. Goodbye! 👋")
        sys.exit(0)

