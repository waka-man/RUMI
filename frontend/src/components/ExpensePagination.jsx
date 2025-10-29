import React from 'react';
import useExpenseStore from '../store/expenseStore';
import './ExpensePagination.css';

const ExpensePagination = () => {
  const { pagination, setPage, setPerPage } = useExpenseStore();
  const { page, perPage, total, pages, hasNext, hasPrev } = pagination;

  const handlePageChange = (newPage) => {
    if (newPage >= 1 && newPage <= pages) {
      setPage(newPage);
      // Scroll to top of page
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const handlePerPageChange = (newPerPage) => {
    setPerPage(Number(newPerPage));
  };

  // Generate page numbers to display
  const getPageNumbers = () => {
    const pageNumbers = [];
    const maxPagesToShow = 5;
    
    if (pages <= maxPagesToShow) {
      // Show all pages if total is small
      for (let i = 1; i <= pages; i++) {
        pageNumbers.push(i);
      }
    } else {
      // Show current page and surrounding pages
      let startPage = Math.max(1, page - 2);
      let endPage = Math.min(pages, page + 2);
      
      if (page <= 3) {
        endPage = maxPagesToShow;
      } else if (page >= pages - 2) {
        startPage = pages - maxPagesToShow + 1;
      }
      
      if (startPage > 1) {
        pageNumbers.push(1);
        if (startPage > 2) pageNumbers.push('...');
      }
      
      for (let i = startPage; i <= endPage; i++) {
        pageNumbers.push(i);
      }
      
      if (endPage < pages) {
        if (endPage < pages - 1) pageNumbers.push('...');
        pageNumbers.push(pages);
      }
    }
    
    return pageNumbers;
  };

  if (total === 0) {
    return null; // Don't show pagination if no results
  }

  const startItem = (page - 1) * perPage + 1;
  const endItem = Math.min(page * perPage, total);

  return (
    <div className="expense-pagination">
      <div className="pagination-info">
        <span>
          Showing {startItem}-{endItem} of {total} expense{total !== 1 ? 's' : ''}
        </span>
        
        <div className="per-page-selector">
          <label htmlFor="perPage">Per page:</label>
          <select
            id="perPage"
            value={perPage}
            onChange={(e) => handlePerPageChange(e.target.value)}
            className="per-page-select"
          >
            <option value="10">10</option>
            <option value="20">20</option>
            <option value="50">50</option>
            <option value="100">100</option>
          </select>
        </div>
      </div>

      {pages > 1 && (
        <div className="pagination-controls">
          <button
            onClick={() => handlePageChange(page - 1)}
            disabled={!hasPrev}
            className="pagination-btn"
            aria-label="Previous page"
          >
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <path 
                d="M12 16l-6-6 6-6" 
                stroke="currentColor" 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
            </svg>
            Previous
          </button>

          <div className="page-numbers">
            {getPageNumbers().map((pageNum, index) => (
              pageNum === '...' ? (
                <span key={`ellipsis-${index}`} className="ellipsis">...</span>
              ) : (
                <button
                  key={pageNum}
                  onClick={() => handlePageChange(pageNum)}
                  className={`page-btn ${page === pageNum ? 'active' : ''}`}
                  aria-label={`Page ${pageNum}`}
                  aria-current={page === pageNum ? 'page' : undefined}
                >
                  {pageNum}
                </button>
              )
            ))}
          </div>

          <button
            onClick={() => handlePageChange(page + 1)}
            disabled={!hasNext}
            className="pagination-btn"
            aria-label="Next page"
          >
            Next
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <path 
                d="M8 4l6 6-6 6" 
                stroke="currentColor" 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
            </svg>
          </button>
        </div>
      )}
    </div>
  );
};

export default ExpensePagination;
