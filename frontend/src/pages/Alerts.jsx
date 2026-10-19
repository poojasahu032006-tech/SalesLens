import React, { useEffect, useState } from 'react';
import api from '../services/api';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import HealthScoreGauge from '../components/common/HealthScoreGauge';
import Badge from '../components/common/Badge';

export default function Alerts() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [insights, setInsights] = useState(null);
  const [dbAlerts, setDbAlerts] = useState([]);
  const [resolvingId, setResolvingId] = useState(null);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [insightRes, alertRes] = await Promise.all([
        api.getBusinessInsights(),
        api.getAlerts({ is_resolved: 'false' }),
      ]);

      if (insightRes.success) setInsights(insightRes.data);
      if (alertRes.success) setDbAlerts(alertRes.data || []);
    } catch (err) {
      setError(err.message || 'Failed to load business alerts and insights');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleResolveAlert = async (alertId) => {
    setResolvingId(alertId);
    try {
      const res = await api.resolveAlert(alertId);
      if (res.success) {
        setDbAlerts((prev) => prev.filter((a) => a.id !== alertId));
      }
    } catch (err) {
      alert(`Could not resolve alert: ${err.message}`);
    } finally {
      setResolvingId(null);
    }
  };

  if (loading) return <LoadingSpinner text="Scanning database triggers and computing business insights..." />;
  if (error) return <ErrorMessage message={error} onRetry={fetchData} />;

  const recommendations = insights?.recommendations || [];
  const healthScore = insights?.business_health_score || 70;
  const healthStatus = insights?.health_status || 'GOOD';

  return (
    <div className="container-fluid px-0">
      <div className="d-flex flex-wrap align-items-center justify-content-between mb-4 gap-2">
        <div>
          <h2 className="fw-bold mb-1 text-dark">Business Insights & Alerts Center</h2>
          <p className="text-muted small mb-0">
            Real-time automated anomaly detection, stockout warnings, and proactive growth recommendations.
          </p>
        </div>
        <button className="btn btn-sm btn-outline-secondary" onClick={fetchData}>
          <i className="bi bi-arrow-clockwise me-1"></i> Run Live Check
        </button>
      </div>

      {/* Row 1: Health Score and Summary */}
      <div className="row g-3 mb-4">
        <div className="col-12 col-md-5">
          <HealthScoreGauge score={healthScore} status={healthStatus} />
        </div>

        <div className="col-12 col-md-7">
          <div className="card shadow-sm border-0 h-100 p-3 d-flex flex-column justify-content-between">
            <h6 className="fw-bold text-dark text-uppercase small mb-2">Automated Diagnostic Metrics</h6>
            <div className="row g-2">
              <div className="col-6">
                <div className="p-3 bg-light rounded-3">
                  <span className="text-muted small">Low-Stock SKUs</span>
                  <div className="fs-4 fw-bold text-danger">{insights?.metrics_snapshot?.low_stock_count || 0}</div>
                  <span className="text-muted" style={{ fontSize: '0.75rem' }}>Below threshold</span>
                </div>
              </div>
              <div className="col-6">
                <div className="p-3 bg-light rounded-3">
                  <span className="text-muted small">Weekly Sales Velocity</span>
                  <div className={`fs-4 fw-bold ${insights?.metrics_snapshot?.weekly_sales_growth_pct >= 0 ? 'text-success' : 'text-danger'}`}>
                    {insights?.metrics_snapshot?.weekly_sales_growth_pct > 0 ? '+' : ''}
                    {insights?.metrics_snapshot?.weekly_sales_growth_pct || 0}%
                  </div>
                  <span className="text-muted" style={{ fontSize: '0.75rem' }}>WoW change</span>
                </div>
              </div>
              <div className="col-6">
                <div className="p-3 bg-light rounded-3">
                  <span className="text-muted small">At-Risk Customers</span>
                  <div className="fs-4 fw-bold text-warning">{insights?.metrics_snapshot?.at_risk_customers_count || 0}</div>
                  <span className="text-muted" style={{ fontSize: '0.75rem' }}>No orders in 90d</span>
                </div>
              </div>
              <div className="col-6">
                <div className="p-3 bg-light rounded-3">
                  <span className="text-muted small">High-Value Dormant</span>
                  <div className="fs-4 fw-bold text-danger">{insights?.metrics_snapshot?.high_value_dormant_count || 0}</div>
                  <span className="text-muted" style={{ fontSize: '0.75rem' }}>LTV &gt; $500</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Row 2: Strategic Action Recommendations */}
      <div className="card shadow-sm border-0 mb-4">
        <div className="card-header bg-white border-0 pt-3 pb-2 d-flex justify-content-between align-items-center">
          <h5 className="fw-bold mb-0 text-dark">Automated Strategic Business Recommendations</h5>
          <span className="badge bg-primary-subtle text-primary border border-primary-subtle">
            {recommendations.length} Action Items
          </span>
        </div>
        <div className="card-body p-0">
          <div className="list-group list-group-flush">
            {recommendations.map((rec, idx) => (
              <div key={idx} className="list-group-item p-3 border-light">
                <div className="d-flex align-items-center justify-content-between mb-1">
                  <div className="d-flex align-items-center">
                    <span className="badge bg-secondary-subtle text-secondary me-2">{rec.category}</span>
                    <h6 className="fw-bold mb-0 text-dark">{rec.headline}</h6>
                  </div>
                  <Badge status={rec.priority} text={rec.priority} size="sm" />
                </div>
                <p className="text-muted small mb-0 ps-1">{rec.detail}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Row 3: Active Database Alerts & Resolver */}
      <div className="card shadow-sm border-0 mb-4">
        <div className="card-header bg-white border-0 pt-3 pb-2 d-flex justify-content-between align-items-center">
          <div>
            <h5 className="fw-bold mb-0 text-dark">Active Operational Alerts ({dbAlerts.length})</h5>
            <span className="text-muted small">Real-time alerts stored in MySQL database table `alerts`</span>
          </div>
        </div>
        <div className="card-body p-0">
          {dbAlerts.length === 0 ? (
            <div className="p-4 text-center text-muted">
              <i className="bi bi-check-circle-fill text-success fs-3 mb-2 d-block"></i>
              All operational alerts are currently resolved.
            </div>
          ) : (
            <div className="list-group list-group-flush">
              {dbAlerts.map((a) => (
                <div key={a.id} className="list-group-item p-3 d-flex align-items-center justify-content-between">
                  <div className="d-flex align-items-start me-3">
                    <div className="me-3 mt-1">
                      <Badge status={a.severity} text={a.severity} size="sm" />
                    </div>
                    <div>
                      <div className="d-flex align-items-center mb-1">
                        <span className="fw-bold text-dark me-2">{a.title}</span>
                        <span className="text-muted" style={{ fontSize: '0.75rem' }}>
                          [{a.alert_type}]
                        </span>
                      </div>
                      <p className="text-muted small mb-0">{a.message}</p>
                    </div>
                  </div>

                  <button
                    className="btn btn-sm btn-outline-success text-nowrap"
                    disabled={resolvingId === a.id}
                    onClick={() => handleResolveAlert(a.id)}
                  >
                    {resolvingId === a.id ? (
                      <span className="spinner-border spinner-border-sm me-1" role="status"></span>
                    ) : (
                      <i className="bi bi-check2 me-1"></i>
                    )}
                    Resolve
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
