import React, { useState, useEffect, useCallback } from 'react';
import useExpenseStore from '../store/expenseStore';
import './ExpenseSearchBar.css';

const ExpenseSearchBar = () => {
  const { searchQuery, setSearchQuery, setPage } = useExpenseStore();
  const [localQuery, setLocalQuery] = useState(searchQuery);

  // Debounce search
  useEffect(() => {
    const timer = setTimeout(() => {
      if (localQuery !== searchQuery) {
        setSearchQuery(localQuery);
        setPage(1); // Reset to first page on new search
      }
    }, 800); // 800ms debounce - wait for user to finish typing

    return () => clearTimeout(timer);
  }, [localQuery, searchQuery, setSearchQuery, setPage]);

  const handleClear = useCallback(() => {
    setLocalQuery('');
    setSearchQuery('');
    setPage(1);
  }, [setSearchQuery, setPage]);

  return (
    <div className="expense-search-bar">
      <div className="search-input-wrapper">
        <svg 
          className="search-icon" 
          width="20" 
          height="20" 
          viewBox="0 0 20 20" 
          fill="none"
        >
          <path 
            d="M9 17A8 8 0 1 0 9 1a8 8 0 0 0 0 16zM19 19l-4.35-4.35" 
            stroke="currentColor" 
            strokeWidth="2" 
            strokeLinecap="round" 
            strokeLinejoin="round"
          />
        </svg>
        <input
          type="text"
          placeholder="Search expenses by name, category, or payer..."
          value={localQuery}
          onChange={(e) => setLocalQuery(e.target.value)}
          className="search-input"
        />
        {localQuery && (
          <button 
            className="clear-btn"
            onClick={handleClear}
            aria-label="Clear search"
          >
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path 
                d="M12 4L4 12M4 4l8 8" 
                stroke="currentColor" 
                strokeWidth="2" 
                strokeLinecap="round"
              />
            </svg>
          </button>
        )}
      </div>
      {localQuery && localQuery !== searchQuery && (
        <div className="searching-indicator">Searching...</div>
      )}
    </div>
  );
};

export default ExpenseSearchBar;
