// Global variables
let pieChart = null;
let lineChart = null;
let categories = [];

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadCategories();
    loadExpenses();
    loadStatistics();
    loadBudgetStatus();
    setupCharts();
});

// Tab switching
function showTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabName).classList.add('active');
    
    // Add active class to clicked button
    event.target.classList.add('active');
    
    // Load data for specific tabs
    if (tabName === 'analytics') {
        loadAnalytics();
    } else if (tabName === 'budgets') {
        loadBudgetStatus();
    } else if (tabName === 'dashboard') {
        loadStatistics();
        loadBudgetStatus();
    }
}

// Load categories
async function loadCategories() {
    try {
        const response = await fetch('/api/categories');
        categories = await response.json();
        
        // Populate category selects
        const selects = ['category', 'filter-category', 'budget-category'];
        selects.forEach(selectId => {
            const select = document.getElementById(selectId);
            select.innerHTML = selectId === 'filter-category' 
                ? '<option value="">All Categories</option>'
                : '<option value="">Select category...</option>';
            
            categories.forEach(cat => {
                const option = document.createElement('option');
                option.value = cat;
                option.textContent = cat;
                select.appendChild(option);
            });
        });
    } catch (error) {
        console.error('Error loading categories:', error);
    }
}

// Add expense
async function addExpense(event) {
    event.preventDefault();
    
    const amount = document.getElementById('amount').value;
    const category = document.getElementById('category').value;
    const description = document.getElementById('description').value;
    
    try {
        const response = await fetch('/api/expenses', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                amount: parseFloat(amount),
                category: category,
                description: description
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Reset form
            document.getElementById('expense-form').reset();
            
            // Reload expenses and statistics
            loadExpenses();
            loadStatistics();
            loadBudgetStatus();
            
            // Show success message
            showNotification('Expense added successfully!', 'success');
        } else {
            showNotification('Error adding expense: ' + data.error, 'error');
        }
    } catch (error) {
        showNotification('Error adding expense: ' + error.message, 'error');
    }
}

// Load expenses
async function loadExpenses() {
    const days = document.getElementById('filter-days').value;
    const category = document.getElementById('filter-category').value;
    
    let url = '/api/expenses?';
    if (days) url += `days=${days}&`;
    if (category) url += `category=${category}`;
    
    try {
        const response = await fetch(url);
        const expenses = await response.json();
        
        const expensesList = document.getElementById('expenses-list');
        
        if (expenses.length === 0) {
            expensesList.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">📭</div>
                    <p>No expenses found. Add your first expense to get started!</p>
                </div>
            `;
            return;
        }
        
        let html = '';
        let total = 0;
        
        expenses.forEach(expense => {
            total += expense.amount;
            const date = new Date(expense.date).toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'short',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
            
            html += `
                <div class="expense-item">
                    <div class="expense-info">
                        <span class="expense-category">${expense.category}</span>
                        <span class="expense-amount">$${expense.amount.toFixed(2)}</span>
                        ${expense.description ? `<div style="margin-top: 5px; color: var(--text-secondary);">${expense.description}</div>` : ''}
                        <div class="expense-date">${date}</div>
                    </div>
                    <button class="delete-btn" onclick="deleteExpense(${expense.id})">Delete</button>
                </div>
            `;
        });
        
        html += `
            <div style="margin-top: 20px; padding: 15px; background: var(--primary-color); color: white; border-radius: 8px; text-align: center;">
                <strong>Total: $${total.toFixed(2)}</strong>
            </div>
        `;
        
        expensesList.innerHTML = html;
    } catch (error) {
        console.error('Error loading expenses:', error);
        showNotification('Error loading expenses', 'error');
    }
}

// Delete expense
async function deleteExpense(id) {
    if (!confirm('Are you sure you want to delete this expense?')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/expenses/${id}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (data.success) {
            loadExpenses();
            loadStatistics();
            loadBudgetStatus();
            showNotification('Expense deleted successfully!', 'success');
        } else {
            showNotification('Error deleting expense', 'error');
        }
    } catch (error) {
        showNotification('Error deleting expense: ' + error.message, 'error');
    }
}

// Load statistics
async function loadStatistics() {
    try {
        const response = await fetch('/api/statistics?days=30');
        const stats = await response.json();
        
        if (stats.error) {
            document.getElementById('total-spent').textContent = '$0.00';
            document.getElementById('avg-daily').textContent = '$0.00';
            document.getElementById('transaction-count').textContent = '0';
            document.getElementById('top-category').textContent = '-';
            return;
        }
        
        document.getElementById('total-spent').textContent = `$${stats.total.toFixed(2)}`;
        document.getElementById('avg-daily').textContent = `$${stats.avg_daily.toFixed(2)}`;
        document.getElementById('transaction-count').textContent = stats.count;
        
        // Find top category
        const topCategory = Object.entries(stats.category_totals)
            .sort((a, b) => b[1] - a[1])[0];
        document.getElementById('top-category').textContent = topCategory ? topCategory[0] : '-';
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

// Set budget
async function setBudget(event) {
    event.preventDefault();
    
    const category = document.getElementById('budget-category').value;
    const amount = document.getElementById('budget-amount').value;
    
    try {
        const response = await fetch('/api/budgets', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                category: category,
                amount: parseFloat(amount)
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('budget-form').reset();
            loadBudgetStatus();
            showNotification('Budget set successfully!', 'success');
        } else {
            showNotification('Error setting budget: ' + data.error, 'error');
        }
    } catch (error) {
        showNotification('Error setting budget: ' + error.message, 'error');
    }
}

// Load budget status
async function loadBudgetStatus() {
    try {
        const response = await fetch('/api/budget-status');
        const data = await response.json();
        
        const budgetStatusDiv = document.getElementById('budget-status');
        const alertsContainer = document.getElementById('alerts-container');
        
        // Display alerts
        if (data.alerts && data.alerts.length > 0) {
            let alertsHtml = '';
            data.alerts.forEach(alert => {
                alertsHtml += `
                    <div class="alert ${alert.type === 'error' ? 'error' : 'warning'}">
                        <span>${alert.message}</span>
                    </div>
                `;
            });
            alertsContainer.innerHTML = alertsHtml;
        } else {
            alertsContainer.innerHTML = '';
        }
        
        // Display budget status
        if (data.status && data.status.length > 0) {
            let html = '';
            data.status.forEach(item => {
                const statusClass = item.exceeded ? 'exceeded' : (item.warning ? 'warning' : '');
                const progressClass = item.exceeded ? 'exceeded' : (item.warning ? 'warning' : '');
                
                html += `
                    <div class="budget-item ${statusClass}">
                        <div class="budget-header">
                            <span class="budget-category">${item.category}</span>
                            <span style="font-weight: bold; color: ${item.exceeded ? 'var(--danger-color)' : 'var(--text-primary)'}">
                                $${item.spent.toFixed(2)} / $${item.budget.toFixed(2)}
                            </span>
                        </div>
                        <div class="budget-progress">
                            <div class="budget-progress-bar ${progressClass}" style="width: ${Math.min(item.percentage, 100)}%"></div>
                        </div>
                        <div class="budget-details">
                            <span>Remaining: $${item.remaining.toFixed(2)}</span>
                            <span>${item.percentage.toFixed(1)}% used</span>
                        </div>
                    </div>
                `;
            });
            budgetStatusDiv.innerHTML = html;
        } else {
            budgetStatusDiv.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">🎯</div>
                    <p>No budgets set. Set a budget to start tracking your spending limits!</p>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading budget status:', error);
    }
}

// Setup charts
function setupCharts() {
    const pieCtx = document.getElementById('pie-chart');
    const lineCtx = document.getElementById('line-chart');
    
    pieChart = new Chart(pieCtx, {
        type: 'pie',
        data: {
            labels: [],
            datasets: [{
                data: [],
                backgroundColor: [
                    '#6366f1', '#8b5cf6', '#ec4899', '#f59e0b',
                    '#10b981', '#06b6d4', '#3b82f6', '#ef4444'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
    
    lineChart = new Chart(lineCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Daily Spending',
                data: [],
                borderColor: '#6366f1',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Load analytics
async function loadAnalytics() {
    try {
        const stats = await fetch('/api/statistics?days=30').then(r => r.json());
        
        if (stats.error) {
            return;
        }
        
        // Update pie chart
        const categories = Object.keys(stats.category_totals);
        const amounts = Object.values(stats.category_totals);
        
        pieChart.data.labels = categories;
        pieChart.data.datasets[0].data = amounts;
        pieChart.update();
        
        // Load expenses for line chart
        const expenses = await fetch('/api/expenses?days=30').then(r => r.json());
        
        // Group by date
        const dailyTotals = {};
        expenses.forEach(exp => {
            const date = exp.date.split(' ')[0];
            if (!dailyTotals[date]) {
                dailyTotals[date] = 0;
            }
            dailyTotals[date] += exp.amount;
        });
        
        const dates = Object.keys(dailyTotals).sort();
        const dailyAmounts = dates.map(d => dailyTotals[d]);
        
        lineChart.data.labels = dates;
        lineChart.data.datasets[0].data = dailyAmounts;
        lineChart.update();
        
        // Category breakdown
        const breakdownDiv = document.getElementById('category-breakdown');
        let html = '';
        
        const sortedCategories = Object.entries(stats.category_totals)
            .sort((a, b) => b[1] - a[1]);
        
        const maxAmount = Math.max(...amounts);
        
        sortedCategories.forEach(([category, amount]) => {
            const percentage = (amount / stats.total) * 100;
            const barWidth = (amount / maxAmount) * 100;
            
            html += `
                <div class="category-item">
                    <span style="font-weight: 600; min-width: 120px;">${category}</span>
                    <div class="category-bar">
                        <div class="category-bar-fill" style="width: ${barWidth}%"></div>
                    </div>
                    <span style="font-weight: bold; min-width: 100px; text-align: right;">
                        $${amount.toFixed(2)} (${percentage.toFixed(1)}%)
                    </span>
                </div>
            `;
        });
        
        breakdownDiv.innerHTML = html;
    } catch (error) {
        console.error('Error loading analytics:', error);
    }
}

// Clear filters
function clearFilters() {
    document.getElementById('filter-days').value = '';
    document.getElementById('filter-category').value = '';
    loadExpenses();
}

// Show notification
function showNotification(message, type = 'success') {
    const alert = document.createElement('div');
    alert.className = `alert ${type}`;
    alert.textContent = message;
    alert.style.position = 'fixed';
    alert.style.top = '20px';
    alert.style.right = '20px';
    alert.style.zIndex = '10000';
    alert.style.minWidth = '300px';
    alert.style.boxShadow = '0 10px 15px -3px rgba(0, 0, 0, 0.1)';
    
    document.body.appendChild(alert);
    
    setTimeout(() => {
        alert.style.opacity = '0';
        alert.style.transition = 'opacity 0.3s ease';
        setTimeout(() => alert.remove(), 300);
    }, 3000);
}

