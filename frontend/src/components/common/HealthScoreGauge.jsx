import React from 'react';

export default function HealthScoreGauge({ score = 75, status = 'GOOD' }) {
  let color = 'primary';
  let badgeColor = 'info';

  if (score >= 80) {
    color = 'success';
    badgeColor = 'success';
  } else if (score >= 65) {
    color = 'warning';
    badgeColor = 'warning';
  } else {
    color = 'danger';
    badgeColor = 'danger';
  }

  return (
    <div className="card h-100 shadow-sm border-0">
      <div className="card-body p-3 d-flex flex-column justify-content-between">
        <div className="d-flex align-items-center justify-content-between">
          <span className="text-muted small fw-semibold text-uppercase">Business Health Score</span>
          <span className={`badge bg-${badgeColor}-subtle text-${badgeColor} border border-${badgeColor}-subtle px-2 py-1`}>
            {status}
          </span>
        </div>

        <div className="my-3 text-center">
          <div className="display-4 fw-bold text-dark">{score}<span className="fs-6 text-muted">/100</span></div>
          <div className="progress mt-2" style={{ height: '8px' }}>
            <div
              className={`progress-bar bg-${color}`}
              role="progressbar"
              style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
              aria-valuenow={score}
              aria-valuemin="0"
              aria-valuemax="100"
            ></div>
          </div>
        </div>

        <p className="text-muted small mb-0 text-center">
          Aggregated index based on stock levels, sales velocity, and customer retention.
        </p>
      </div>
    </div>
  );
}
