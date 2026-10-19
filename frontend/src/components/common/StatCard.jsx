import React from 'react';

export default function StatCard({
  title,
  value,
  subtext,
  icon,
  badgeText,
  badgeType = 'primary', // 'success', 'danger', 'warning', 'info'
  iconBg = 'primary-subtle',
  iconColor = 'primary',
}) {
  return (
    <div className="card h-100 shadow-sm border-0 stat-card">
      <div className="card-body p-3">
        <div className="d-flex align-items-center justify-content-between mb-2">
          <span className="text-muted small fw-semibold text-uppercase tracking-wide">{title}</span>
          <div
            className={`rounded-3 p-2 d-flex align-items-center justify-content-center bg-${iconBg} text-${iconColor}`}
            style={{ width: '38px', height: '38px' }}
          >
            <i className={`bi ${icon} fs-5`}></i>
          </div>
        </div>

        <div className="d-flex align-items-baseline justify-content-between mt-1">
          <h3 className="fw-bold mb-0 text-dark">{value}</h3>
          {badgeText && (
            <span className={`badge bg-${badgeType}-subtle text-${badgeType} border border-${badgeType}-subtle px-2 py-1`}>
              {badgeText}
            </span>
          )}
        </div>

        {subtext && <p className="text-muted small mb-0 mt-2">{subtext}</p>}
      </div>
    </div>
  );
}
