import React, { useEffect, useState } from 'react';
import api from '../../services/api';

export default function Navbar({ onToggleSidebar }) {
  const [health, setHealth] = useState({ connected: false, checking: true });

  useEffect(() => {
    api.getHealth()
      .then((res) => {
        if (res.success && res.data?.database?.connected) {
          setHealth({ connected: true, checking: false, version: res.data.database.server_version });
        } else {
          setHealth({ connected: false, checking: false });
        }
      })
      .catch(() => {
        setHealth({ connected: false, checking: false });
      });
  }, []);

  return (
    <nav className="navbar navbar-expand-lg navbar-light bg-white border-bottom sticky-top px-3 py-2">
      <div className="container-fluid px-0">
        <button
          className="btn btn-outline-secondary d-lg-none me-2 p-1 px-2"
          type="button"
          onClick={onToggleSidebar}
          aria-label="Toggle navigation"
        >
          <i className="bi bi-list fs-5"></i>
        </button>

        <div className="d-flex align-items-center">
          <div className="bg-primary text-white rounded-3 p-2 d-flex align-items-center justify-content-center me-2" style={{ width: '36px', height: '36px' }}>
            <i className="bi bi-graph-up-arrow fs-5"></i>
          </div>
          <div>
            <span className="navbar-brand mb-0 h1 fw-bold fs-5 text-dark me-1">SalesLens</span>
            <span className="badge bg-primary-subtle text-primary border border-primary-subtle d-none d-sm-inline-block">
              Retail BI
            </span>
          </div>
        </div>

        <div className="d-flex align-items-center ms-auto gap-3">
          {/* Live API & MySQL Status Indicator */}
          <div className="d-flex align-items-center small text-muted bg-light px-3 py-1 rounded-pill border">
            <span
              className={`rounded-circle d-inline-block me-2 ${health.connected ? 'bg-success' : 'bg-danger'}`}
              style={{ width: '8px', height: '8px' }}
            ></span>
            <span className="d-none d-md-inline me-1">Flask & MySQL:</span>
            <span className={`fw-semibold ${health.connected ? 'text-success' : 'text-danger'}`}>
              {health.checking ? 'Connecting...' : health.connected ? 'Connected' : 'Offline'}
            </span>
          </div>

          <div className="text-muted small d-none d-lg-block border-start ps-3">
            <span className="fw-semibold text-dark">Portfolio Project</span>
            <span className="text-secondary ms-1">| Python · Flask · SQL · React</span>
          </div>
        </div>
      </div>
    </nav>
  );
}
