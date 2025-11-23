#!/usr/bin/env python3
"""
Flask Web Application for Smart Expense Tracker
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
from expense_tracker import ExpenseTracker
from datetime import datetime, timedelta
import json
import os

app = Flask(__name__)
tracker = ExpenseTracker()

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """Get all expenses or filtered expenses"""
    days = request.args.get('days', type=int)
    category = request.args.get('category', type=str)
    
    filtered = tracker.expenses.copy()
    
    if days:
        cutoff_date = datetime.now() - timedelta(days=days)
        filtered = [e for e in filtered 
                   if datetime.strptime(e['date'], '%Y-%m-%d %H:%M:%S') >= cutoff_date]
    
    if category:
        filtered = [e for e in filtered if e['category'] == category]
    
    # Sort by date, newest first
    filtered.sort(key=lambda x: x['date'], reverse=True)
    
    return jsonify(filtered)

@app.route('/api/expenses', methods=['POST'])
def add_expense():
    """Add a new expense"""
    data = request.json
    try:
        expense = tracker.add_expense(
            amount=data['amount'],
            category=data['category'],
            description=data.get('description', '')
        )
        return jsonify({'success': True, 'expense': expense}), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """Delete an expense"""
    success = tracker.delete_expense(expense_id)
    if success:
        return jsonify({'success': True}), 200
    return jsonify({'success': False, 'error': 'Expense not found'}), 404

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get spending statistics"""
    days = request.args.get('days', 30, type=int)
    stats = tracker.get_statistics(days)
    
    if stats is None:
        return jsonify({'error': 'No expenses found'}), 404
    
    return jsonify(stats)

@app.route('/api/budgets', methods=['GET'])
def get_budgets():
    """Get all budgets"""
    budget_file = 'budgets.json'
    if os.path.exists(budget_file):
        with open(budget_file, 'r') as f:
            budgets = json.load(f)
        return jsonify(budgets)
    return jsonify({})

@app.route('/api/budgets', methods=['POST'])
def set_budget():
    """Set a budget for a category"""
    data = request.json
    try:
        tracker.set_budget(data['category'], data['amount'])
        return jsonify({'success': True}), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/budget-status', methods=['GET'])
def get_budget_status():
    """Get budget status with alerts"""
    budget_file = 'budgets.json'
    if not os.path.exists(budget_file):
        return jsonify({'budgets': {}, 'alerts': []})
    
    with open(budget_file, 'r') as f:
        budgets = json.load(f)
    
    # Get current month expenses
    now = datetime.now()
    month_start = datetime(now.year, now.month, 1)
    month_expenses = [e for e in tracker.expenses 
                     if datetime.strptime(e['date'], '%Y-%m-%d %H:%M:%S') >= month_start]
    
    from collections import defaultdict
    category_totals = defaultdict(float)
    for exp in month_expenses:
        category_totals[exp['category']] += exp['amount']
    
    budget_status = []
    alerts = []
    
    for category, budget in budgets.items():
        spent = category_totals.get(category, 0)
        remaining = budget - spent
        percentage = (spent / budget) * 100 if budget > 0 else 0
        
        status_item = {
            'category': category,
            'budget': budget,
            'spent': spent,
            'remaining': remaining,
            'percentage': percentage,
            'exceeded': spent > budget,
            'warning': percentage >= 80 and spent <= budget
        }
        budget_status.append(status_item)
        
        if spent > budget:
            alerts.append({
                'type': 'error',
                'message': f'{category} budget exceeded by ${spent - budget:.2f}!'
            })
        elif percentage >= 80:
            alerts.append({
                'type': 'warning',
                'message': f'{category} budget is {percentage:.1f}% used!'
            })
    
    return jsonify({
        'status': budget_status,
        'alerts': alerts
    })

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get available categories"""
    return jsonify(tracker.categories)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

