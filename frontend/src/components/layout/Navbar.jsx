
import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../../services/api';
import { useAuth } from '../../context/AuthContext';

export default function Navbar({ onToggleSidebar }) {
  const [health, setHealth] = useState({
    connected: false,
    checking: true,
  });

  const { user, logout } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    let active = true;

    api.getHealth()
      .then((res) => {
        if (!active) return;

        if (res.success && res.data?.database?.connected) {
          setHealth({
            connected: true,
            checking: false,
            version: res.data.database.server_version,
          });
        } else {
          setHealth({ connected: false, checking: false });
        }
      })
      .catch(() => {
        if (active) {
          setHealth({ connected: false, checking: false });
        }
      });

    return () => {
      active = false;
    };
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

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
          <div
            className="bg-primary text-white rounded-3 p-2 d-flex align-items-center justify-content-center me-2"
            style={{ width: '36px', height: '36px' }}
          >
            <i className="bi bi-graph-up-arrow fs-5"></i>
          </div>

          <div>
            <span className="navbar-brand mb-0 h1 fw-bold fs-5 text-dark me-1">
              SalesLens
            </span>
            <span className="badge bg-primary-subtle text-primary border border-primary-subtle d-none d-sm-inline-block">
              Retail BI
            </span>
          </div>
        </div>

        <div className="d-flex align-items-center ms-auto gap-2 gap-md-3">
          <div className="d-flex align-items-center small text-muted bg-light px-2 px-md-3 py-1 rounded-pill border">
            <span
              className={`rounded-circle d-inline-block me-2 ${
                health.connected ? 'bg-success' : 'bg-danger'
              }`}
              style={{ width: '8px', height: '8px' }}
            ></span>

            <span className="d-none d-md-inline me-1">Flask & MySQL:</span>

            <span
              className={`fw-semibold ${
                health.connected ? 'text-success' : 'text-danger'
              }`}
            >
              {health.checking
                ? 'Connecting...'
                : health.connected
                  ? 'Connected'
                  : 'Offline'}
            </span>
          </div>

          {user && (
            <div className="d-flex align-items-center gap-2 border-start ps-2 ps-md-3">
              <div className="d-none d-md-block text-end">
                <div className="small fw-semibold text-dark">
                  {user.username}
                </div>
                <div className="text-secondary" style={{ fontSize: '11px' }}>
                  {user.role}
                </div>
              </div>

              <button
                type="button"
                className="btn btn-outline-danger btn-sm"
                onClick={handleLogout}
                title="Sign out"
              >
                <i className="bi bi-box-arrow-right me-md-1"></i>
                <span className="d-none d-md-inline">Logout</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
}
