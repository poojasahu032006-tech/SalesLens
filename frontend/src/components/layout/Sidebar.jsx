import React from 'react';
import { NavLink } from 'react-router-dom';

export default function Sidebar({ isOpen, onClose }) {
  const navItems = [
    { label: 'Executive Dashboard', path: '/', icon: 'bi-speedometer2' },
    { label: 'Sales Analytics', path: '/sales-analytics', icon: 'bi-graph-up' },
    { label: 'Customer Analytics', path: '/customer-analytics', icon: 'bi-people' },
    { label: 'Product Analytics', path: '/product-analytics', icon: 'bi-pie-chart' },
    { label: 'Inventory & Stock', path: '/inventory', icon: 'bi-box-seam' },
    { label: 'Business Insights & Alerts', path: '/alerts', icon: 'bi-bell' },
  ];

  const dataItems = [
    { label: 'Products Catalog', path: '/products', icon: 'bi-tags' },
    { label: 'Customers Directory', path: '/customers', icon: 'bi-person-badge' },
    { label: 'Orders Transactions', path: '/orders', icon: 'bi-receipt' },
  ];

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div
          className="modal-backdrop fade show d-lg-none"
          onClick={onClose}
          style={{ zIndex: 1040 }}
        ></div>
      )}

      <aside
        className={`bg-white border-end sidebar ${isOpen ? 'show' : ''}`}
        style={{
          width: '260px',
          minHeight: 'calc(100vh - 57px)',
          transition: 'all 0.3s ease',
        }}
      >
        <div className="p-3">
          <div className="text-muted small text-uppercase fw-bold mb-2 px-3 tracking-wider">
            Intelligence Modules
          </div>
          <ul className="nav nav-pills flex-column mb-3">
            {navItems.map((item) => (
              <li className="nav-item mb-1" key={item.path}>
                <NavLink
                  to={item.path}
                  onClick={onClose}
                  className={({ isActive }) =>
                    `nav-link d-flex align-items-center px-3 py-2 rounded-3 text-secondary ${
                      isActive ? 'active bg-primary text-white shadow-sm fw-semibold' : 'hover-bg'
                    }`
                  }
                >
                  <i className={`bi ${item.icon} me-2 fs-6`}></i>
                  <span>{item.label}</span>
                </NavLink>
              </li>
            ))}
          </ul>

          <div className="text-muted small text-uppercase fw-bold mb-2 px-3 tracking-wider border-top pt-3">
            Operational Records
          </div>
          <ul className="nav nav-pills flex-column">
            {dataItems.map((item) => (
              <li className="nav-item mb-1" key={item.path}>
                <NavLink
                  to={item.path}
                  onClick={onClose}
                  className={({ isActive }) =>
                    `nav-link d-flex align-items-center px-3 py-2 rounded-3 text-secondary ${
                      isActive ? 'active bg-primary text-white shadow-sm fw-semibold' : 'hover-bg'
                    }`
                  }
                >
                  <i className={`bi ${item.icon} me-2 fs-6`}></i>
                  <span>{item.label}</span>
                </NavLink>
              </li>
            ))}
          </ul>

          <div className="mt-4 p-3 bg-light rounded-3 text-muted small border">
            <div className="fw-bold text-dark mb-1">Architecture</div>
            <div className="small">MySQL 8 · Flask REST · Pandas · React 18</div>
          </div>
        </div>
      </aside>
    </>
  );
}
