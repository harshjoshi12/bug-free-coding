# 💰 Smart Expense Tracker

A comprehensive Python-based personal finance management tool that helps you track expenses, set budgets, and visualize your spending habits.

## Features

✨ **Core Functionality:**
- Add, view, and delete expenses with categories
- Track expenses by date and category
- View statistics and spending patterns
- Set monthly budgets for different categories
- Budget alerts when limits are exceeded
- Beautiful data visualizations (pie charts and line graphs)
- Export detailed reports to text files

📊 **Categories:**
- Food
- Transport
- Entertainment
- Shopping
- Bills
- Health
- Education
- Other

## Installation

1. Make sure you have Python 3.6+ installed
2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Web Application (Recommended)

Run the Flask web application:
```bash
python app.py
```

Then open your browser and navigate to:
```
http://localhost:5000
```

The web interface provides:
- 📊 **Dashboard** - Overview with statistics and quick actions
- 💸 **Expenses** - Add, view, filter, and delete expenses
- 🎯 **Budgets** - Set and monitor monthly budgets with alerts
- 📈 **Analytics** - Interactive charts and category breakdowns

### Command Line Interface

Alternatively, you can use the command-line interface:
```bash
python expense_tracker.py
```

### Menu Options (CLI)

1. **Add Expense** - Record a new expense with amount, category, and optional description
2. **View All Expenses** - See all your recorded expenses
3. **View Recent Expenses** - Filter expenses by number of days
4. **View Expenses by Category** - See expenses for a specific category
5. **Delete Expense** - Remove an expense by ID
6. **View Statistics** - Get spending statistics for a time period
7. **Set Budget** - Set monthly budget limits for categories
8. **Check Budget Status** - See if you're within budget with alerts
9. **Visualize Expenses** - Generate charts showing spending patterns
10. **Export Report** - Save a detailed text report of all expenses
11. **Exit** - Close the application

## Data Storage

- Expenses are stored in `expenses.json`
- Budgets are stored in `budgets.json`
- Visualizations are saved as PNG images
- Reports are exported as text files

## Example Workflow

1. Start by adding some expenses
2. Set budgets for categories you want to track
3. View statistics to understand your spending
4. Check budget status regularly to stay on track
5. Use visualizations to see spending trends
6. Export reports for record-keeping

## Features in Detail

### Budget Alerts
- Get warnings when you exceed 80% of your budget
- Alerts when budgets are exceeded
- Monthly budget tracking

### Visualizations
- Pie chart showing spending by category
- Line graph showing daily spending trends
- Automatically saved as PNG files

### Statistics
- Total spending over time periods
- Average daily spending
- Category-wise breakdown with percentages

## Requirements

- Python 3.6+
- Flask (for web application)
- matplotlib (for visualizations)

## License

This is a free-to-use personal project.

---

**Enjoy tracking your expenses! 💰📊**

