import { useState, useEffect } from 'react';
import useSettlementStore from '../store/settlementStore';
import useAuthStore from '../store/authStore';
import './Modal.css';

const CommentsModal = ({ settlement, onClose }) => {
  const { user } = useAuthStore();
  const { comments, loading, fetchComments, addComment } = useSettlementStore();
  const [newComment, setNewComment] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    if (settlement) {
      fetchComments(settlement.id);
    }
  }, [settlement, fetchComments]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!newComment.trim()) return;

    try {
      await addComment(settlement.id, { comment: newComment.trim() });
      setNewComment('');
      setError('');
    } catch (err) {
      setError(err.message || 'Failed to add comment');
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric',
      year: date.getFullYear() !== now.getFullYear() ? 'numeric' : undefined
    });
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content modal-large" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>SETTLEMENT COMMENTS</h2>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>

        <div className="modal-body">
          <div className="settlement-summary-compact">
            <span className="amount">R₣{parseFloat(settlement.amount).toFixed(2)}</span>
            <span className="parties">
              {settlement.from_user_name} → {settlement.to_user_name}
            </span>
            <span className={`status-badge status-${settlement.status}`}>
              {settlement.status.toUpperCase()}
            </span>
          </div>

          {error && (
            <div className="error-message">{error}</div>
          )}

          {/* Comments List */}
          <div className="comments-section">
            {loading && comments.length === 0 ? (
              <div className="loading-comments">Loading comments...</div>
            ) : comments.length === 0 ? (
              <div className="no-comments">
                <p>No comments yet.</p>
                <p className="hint">Be the first to add a comment!</p>
              </div>
            ) : (
              <div className="comments-list">
                {comments.map((comment) => (
                  <div key={comment.id} className="comment">
                    <div className="comment-header">
                      <span className="comment-author">
                        {comment.user_id === user.id ? 'You' : comment.user_name}
                      </span>
                      <span className="comment-date">
                        {formatDate(comment.created_at)}
                      </span>
                    </div>
                    <div className="comment-body">
                      {comment.comment}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Add Comment Form */}
          <form onSubmit={handleSubmit} className="comment-form">
            <div className="form-group">
              <textarea
                value={newComment}
                onChange={(e) => setNewComment(e.target.value)}
                placeholder="Add a comment..."
                rows="3"
                disabled={loading}
                className="comment-input"
              />
            </div>
            <div className="comment-actions">
              <button
                type="submit"
                className="btn-primary"
                disabled={loading || !newComment.trim()}
              >
                {loading ? 'Adding...' : 'Add Comment'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default CommentsModal;
