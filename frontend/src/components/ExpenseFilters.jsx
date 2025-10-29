import React, { useState, useEffect } from 'react';
import useExpenseStore from '../store/expenseStore';
import './ExpenseFilters.css';

const ExpenseFilters = ({ households, selectedHousehold, onHouseholdChange }) => {
  const { 
    searchQuery, 
    setSearchQuery, 
    sortBy, 
    sortOrder, 
    setSortBy, 
    setSortOrder,
    filters,
    setFilter,
    setPage 
  } = useExpenseStore();
  
  const [localQuery, setLocalQuery] = useState(searchQuery);
  const [isSearching, setIsSearching] = useState(false);

  // Debounce search
  useEffect(() => {
    setIsSearching(true);
    const timer = setTimeout(() => {
      if (localQuery !== searchQuery) {
        setSearchQuery(localQuery);
        setPage(1);
      }
      setIsSearching(false);
    }, 800);

    return () => {
      clearTimeout(timer);
      setIsSearching(false);
    };
  }, [localQuery, searchQuery, setSearchQuery, setPage]);

  const handleClearSearch = () => {
    setLocalQuery('');
    setSearchQuery('');
    setPage(1);
  };

  const handleSortChange = (field) => {
    setSortBy(field);
    setPage(1);
  };

  const handleOrderToggle = () => {
    setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    setPage(1);
  };

  const sortOptions = [
    { value: 'date', label: 'DATE' },
    { value: 'amount', label: 'AMOUNT' },
    { value: 'name', label: 'NAME' },
    { value: 'category', label: 'CATEGORY' },
    { value: 'payer', label: 'PAYER' },
  ];

  return (
    <div className="expense-filters">
      {/* Search Bar */}
      <div className="filter-section search-section">
        <label htmlFor="expense-search" className="filter-label">
          SEARCH
          {isSearching && <span className="searching-indicator"> [SEARCHING...]</span>}
        </label>
        <div className="search-input-wrapper">
          <input
            id="expense-search"
            type="text"
            placeholder="name, category, or payer..."
            value={localQuery}
            onChange={(e) => setLocalQuery(e.target.value)}
            className="filter-input"
          />
          {localQuery && (
            <button 
              className="clear-btn"
              onClick={handleClearSearch}
              aria-label="Clear search"
              type="button"
            >
              ✕
            </button>
          )}
        </div>
      </div>

      {/* Filter Grid */}
      <div className="filter-grid">
        {/* Household Filter */}
        <div className="filter-section">
          <label htmlFor="household-filter" className="filter-label">
            HOUSEHOLD
          </label>
          <select
            id="household-filter"
            value={selectedHousehold}
            onChange={(e) => onHouseholdChange(e.target.value)}
            className="filter-select"
          >
            <option value="all">-- ALL HOUSEHOLDS --</option>
            {households.map(household => (
              <option key={household.id} value={household.id}>
                {household.name.toUpperCase()}
              </option>
            ))}
          </select>
        </div>

        {/* Status Filter */}
        <div className="filter-section">
          <label htmlFor="status-filter" className="filter-label">
            STATUS
          </label>
          <select
            id="status-filter"
            value={filters.status}
            onChange={(e) => setFilter('status', e.target.value)}
            className="filter-select"
          >
            <option value="all">-- ALL EXPENSES --</option>
            <option value="approved">APPROVED</option>
            <option value="pending">PENDING APPROVAL</option>
            <option value="my-pending">AWAITING MY APPROVAL</option>
          </select>
        </div>

        {/* Sort By */}
        <div className="filter-section">
          <label htmlFor="sort-by" className="filter-label">
            SORT BY
          </label>
          <select
            id="sort-by"
            value={sortBy}
            onChange={(e) => handleSortChange(e.target.value)}
            className="filter-select"
          >
            {sortOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        {/* Sort Order */}
        <div className="filter-section">
          <label htmlFor="sort-order" className="filter-label">
            ORDER
          </label>
          <button
            id="sort-order"
            onClick={handleOrderToggle}
            className="filter-button"
            type="button"
          >
            {sortOrder === 'asc' ? '↑ ASCENDING' : '↓ DESCENDING'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default ExpenseFilters;
