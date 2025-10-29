import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import useExpenseStore from '../store/expenseStore';
import './DashboardRecentExpenses.css';

const DashboardRecentExpenses = () => {
  const navigate = useNavigate();
  const { recentExpenses, fetchRecentExpenses, isLoading } = useExpenseStore();

  useEffect(() => {
    fetchRecentExpenses();
  }, [fetchRecentExpenses]);

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount);
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now - date);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 0) return 'Today';
    if (diffDays === 1) return 'Yesterday';
    if (diffDays <= 7) return `${diffDays} days ago`;
    
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric',
      year: date.getFullYear() !== now.getFullYear() ? 'numeric' : undefined
    });
  };

  const getCategoryIcon = (category) => {
    const icons = {
      'Groceries': '🛒',
      'Utilities': '💡',
      'Rent': '🏠',
      'Transportation': '🚗',
      'Entertainment': '🎬',
      'Dining': '🍽️',
      'Healthcare': '⚕️',
      'Other': '📦',
    };
    return icons[category] || '📦';
  };

  if (isLoading) {
    return (
      <div className="dashboard-recent-expenses">
        <div className="recent-header">
          <h3>Recent Expenses</h3>
        </div>
        <div className="loading">Loading...</div>
      </div>
    );
  }

  return (
    <div className="dashboard-recent-expenses">
      <div className="recent-header">
        <h3>Recent Expenses</h3>
        <button 
          className="view-all-btn"
          onClick={() => navigate('/expenses')}
        >
          View All
        </button>
      </div>

      {recentExpenses.length === 0 ? (
        <div className="no-expenses">
          <p>No recent expenses</p>
          <button 
            className="add-expense-btn"
            onClick={() => navigate('/expenses')}
          >
            Add Your First Expense
          </button>
        </div>
      ) : (
        <div className="expenses-list">
          {recentExpenses.map((expense) => (
            <div 
              key={expense.id} 
              className="expense-item"
              onClick={() => navigate(`/expenses/${expense.id}`)}
            >
              <div className="expense-icon">
                {getCategoryIcon(expense.category)}
              </div>
              <div className="expense-details">
                <div className="expense-name">{expense.expense_name}</div>
                <div className="expense-meta">
                  <span className="category">{expense.category}</span>
                  <span className="separator">•</span>
                  <span className="date">{formatDate(expense.expense_date)}</span>
                  {expense.paid_by_name && (
                    <>
                      <span className="separator">•</span>
                      <span className="payer">Paid by {expense.paid_by_name}</span>
                    </>
                  )}
                </div>
              </div>
              <div className="expense-amount">
                {formatCurrency(expense.total_amount)}
              </div>
            </div>
          ))}
        </div>
      )}

      {recentExpenses.length > 0 && (
        <div className="recent-footer">
          <button 
            className="view-all-link"
            onClick={() => navigate('/expenses')}
          >
            See all expenses →
          </button>
        </div>
      )}
    </div>
  );
};

export default DashboardRecentExpenses;
