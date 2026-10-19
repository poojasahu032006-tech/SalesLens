import React from 'react';

export default function Badge({ status, text, size = 'sm' }) {
  let bgClass = 'bg-secondary-subtle text-secondary';
  const val = (status || text || '').toUpperCase();

  if (['COMPLETED', 'ACTIVE', 'HEALTHY', 'IN_STOCK', 'HIGH VALUE CUSTOMER', 'EXCELLENT'].includes(val)) {
    bgClass = 'bg-success-subtle text-success border border-success-subtle';
  } else if (['PENDING', 'WARNING', 'LOW_STOCK', 'REGULAR CUSTOMER', 'GOOD', 'MEDIUM'].includes(val)) {
    bgClass = 'bg-warning-subtle text-warning border border-warning-subtle';
  } else if (['CANCELLED', 'REFUNDED', 'CRITICAL', 'OUT_OF_STOCK', 'AT RISK CUSTOMER', 'ATTENTION_NEEDED', 'HIGH'].includes(val)) {
    bgClass = 'bg-danger-subtle text-danger border border-danger-subtle';
  } else if (['NEW CUSTOMER', 'INFO', 'LOW'].includes(val)) {
    bgClass = 'bg-info-subtle text-info border border-info-subtle';
  }

  return (
    <span className={`badge ${bgClass} fw-semibold ${size === 'sm' ? 'px-2 py-1' : 'px-3 py-2'}`}>
      {text || status}
    </span>
  );
}
