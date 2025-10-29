import React from 'react';
import useExpenseStore from '../store/expenseStore';
import './ExpenseSortControls.css';

const ExpenseSortControls = () => {
  const { sortBy, sortOrder, setSortBy, setSortOrder, setPage } = useExpenseStore();

  const handleSortChange = (field) => {
    setSortBy(field);
    setPage(1);
  };

  const handleOrderToggle = () => {
    setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    setPage(1);
  };

  const sortOptions = [
    { value: 'date', label: 'Date' },
    { value: 'amount', label: 'Amount' },
    { value: 'name', label: 'Name' },
    { value: 'category', label: 'Category' },
    { value: 'payer', label: 'Payer' },
  ];

  return (
    <div className="expense-sort-controls">
      <label className="sort-label">Sort by:</label>
      
      <div className="sort-controls-wrapper">
        <select
          value={sortBy}
          onChange={(e) => handleSortChange(e.target.value)}
          className="sort-select"
        >
          {sortOptions.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>

        <button
          onClick={handleOrderToggle}
          className="sort-order-btn"
          title={sortOrder === 'asc' ? 'Ascending' : 'Descending'}
        >
          {sortOrder === 'asc' ? (
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <path 
                d="M10 4v12M6 8l4-4 4 4" 
                stroke="currentColor" 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
            </svg>
          ) : (
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <path 
                d="M10 16V4M6 12l4 4 4-4" 
                stroke="currentColor" 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
            </svg>
          )}
          <span className="order-text">
            {sortOrder === 'asc' ? 'Ascending' : 'Descending'}
          </span>
        </button>
      </div>
    </div>
  );
};

export default ExpenseSortControls;
