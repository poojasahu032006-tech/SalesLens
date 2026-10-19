import React from 'react';

export default function ErrorMessage({ message, onRetry }) {
  return (
    <div className="alert alert-danger d-flex align-items-center justify-content-between p-3 my-3 shadow-sm border-0" role="alert">
      <div className="d-flex align-items-center">
        <i className="bi bi-exclamation-triangle-fill fs-4 me-3 text-danger"></i>
        <div>
          <h6 className="alert-heading mb-1 fw-bold">API Communication Error</h6>
          <p className="mb-0 small">{message || 'Unable to connect to Flask backend at http://127.0.0.1:5000/api.'}</p>
        </div>
      </div>
      {onRetry && (
        <button className="btn btn-sm btn-outline-danger ms-3" onClick={onRetry}>
          <i className="bi bi-arrow-clockwise me-1"></i> Retry
        </button>
      )}
    </div>
  );
}
