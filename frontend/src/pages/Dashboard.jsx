import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';
import StatCard from '../components/common/StatCard';
import HealthScoreGauge from '../components/common/HealthScoreGauge';
import TrendLineChart from '../components/charts/TrendLineChart';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import Badge from '../components/common/Badge';

export default function Dashboard() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [summary, setSummary] = useState(null);
  const [trends, setTrends] = useState(null);
  const [insights, setInsights] = useState(null);
  const [lowStock, setLowStock] = useState([]);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [sumRes, trendRes, insightRes, stockRes] = await Promise.all([
        api.getAnalyticsSummary(),
        api.getSalesTrends(45),
        api.getBusinessInsights(),
        api.getLowStockItems(),
      ]);

      if (sumRes.success) setSummary(sumRes.data);
      if (trendRes.success) setTrends(trendRes.data);
      if (insightRes.success) setInsights(insightRes.data);
      if (stockRes.success) setLowStock(stockRes.data || []);
    } catch (err) {
      setError(err.message || 'Failed to fetch executive dashboard data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  if (loading) return <LoadingSpinner text="Loading Executive Intelligence Dashboard..." />;
  if (error) return <ErrorMessage message={error} onRetry={fetchData} />;

  const kpis = summary?.kpis || {};
  const velocity = trends?.velocity || {};
  const healthScore = insights?.business_health_score || 75;
  const healthStatus = insights?.health_status || 'GOOD';

  return (
    <div className="container-fluid px-0">
      {/* Header */}
      <div className="d-flex flex-wrap align-items-center justify-content-between mb-4 gap-2">
        <div>
          <h2 className="fw-bold mb-1 text-dark">Executive Intelligence Dashboard</h2>
          <p className="text-muted small mb-0">
            Real-time retail operational KPIs, automated profit margins, and proactive business trends.
          </p>
        </div>
        <div className="d-flex gap-2">
          <button className="btn btn-sm btn-outline-secondary" onClick={fetchData}>
            <i className="bi bi-arrow-clockwise me-1"></i> Refresh Metrics
          </button>
          <Link to="/alerts" className="btn btn-sm btn-primary">
            <i className="bi bi-bell-fill me-1"></i> Action Center ({insights?.alerts_count || 0})
          </Link>
        </div>
      </div>

      {/* Row 1: Primary Financial KPIs */}
      <div className="row g-3 mb-4">
        <div className="col-12 col-sm-6 col-xl-3">
          <StatCard
            title="Total Revenue"
            value={`$${Number(kpis.total_sales || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
            subtext={`${kpis.completed_orders || 0} completed transactions`}
            icon="bi-currency-dollar"
            badgeText={velocity.wow_growth_pct ? `${velocity.wow_growth_pct > 0 ? '+' : ''}${velocity.wow_growth_pct}% WoW` : undefined}
            badgeType={velocity.wow_growth_pct >= 0 ? 'success' : 'danger'}
            iconBg="primary-subtle"
            iconColor="primary"
          />
        </div>

        <div className="col-12 col-sm-6 col-xl-3">
          <StatCard
            title="Net Profit"
            value={`$${Number(kpis.total_profit || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
            subtext="Calculated from item unit costs"
            icon="bi-cash-stack"
            badgeText={`${kpis.profit_margin_pct || 0}% Margin`}
            badgeType="success"
            iconBg="success-subtle"
            iconColor="success"
          />
        </div>

        <div className="col-12 col-sm-6 col-xl-3">
          <StatCard
            title="Average Order Value"
            value={`$${Number(kpis.average_order_value || 0).toFixed(2)}`}
            subtext="Per completed customer order"
            icon="bi-bag-check"
            iconBg="info-subtle"
            iconColor="info"
          />
        </div>

        <div className="col-12 col-sm-6 col-xl-3">
          <StatCard
            title="Total Customer Base"
            value={kpis.total_customers || 0}
            subtext="Registered consumer profiles"
            icon="bi-people"
            badgeText={`${kpis.total_customers || 0} Active`}
            badgeType="primary"
            iconBg="secondary-subtle"
            iconColor="dark"
          />
        </div>
      </div>

      {/* Row 2: Secondary Operational Metrics */}
      <div className="row g-3 mb-4">
        <div className="col-6 col-md-3">
          <StatCard
            title="Total Orders"
            value={kpis.total_orders || 0}
            subtext={`${kpis.completed_orders || 0} completed`}
            icon="bi-receipt"
            iconBg="light"
            iconColor="secondary"
          />
        </div>
        <div className="col-6 col-md-3">
          <StatCard
            title="Total Discounts"
            value={`$${Number(kpis.total_discounts || 0).toFixed(2)}`}
            subtext="Promotional deductions"
            icon="bi-percent"
            badgeText={kpis.total_sales > 0 ? `${((kpis.total_discounts / kpis.total_sales) * 100).toFixed(1)}% Rate` : '0.0% Rate'}
            badgeType="warning"
            iconBg="warning-subtle"
            iconColor="warning"
          />
        </div>
        <div className="col-6 col-md-3">
          <StatCard
            title="Low Stock Items"
            value={summary?.inventory?.low_stock_products || 0}
            subtext="Products below reorder level"
            icon="bi-exclamation-triangle"
            badgeText={summary?.inventory?.low_stock_products > 0 ? 'Action Req' : 'Optimal'}
            badgeType={summary?.inventory?.low_stock_products > 0 ? 'danger' : 'success'}
            iconBg="danger-subtle"
            iconColor="danger"
          />
        </div>
        <div className="col-6 col-md-3">
          <StatCard
            title="Unresolved Alerts"
            value={summary?.alerts?.unresolved_count || 0}
            subtext="Operational business triggers"
            icon="bi-bell"
            badgeText="Active"
            badgeType="danger"
            iconBg="danger-subtle"
            iconColor="danger"
          />
        </div>
      </div>

      {/* Row 3: Main Chart & Business Health Score */}
      <div className="row g-3 mb-4">
        <div className="col-12 col-xl-8">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-0 d-flex justify-content-between align-items-center">
              <div>
                <h5 className="fw-bold mb-0 text-dark">Revenue & Profit Trajectory (Last 45 Days)</h5>
                <span className="text-muted small">Daily revenue trends with 7-day smoothing and realized margins</span>
              </div>
              <Link to="/sales-analytics" className="btn btn-sm btn-outline-primary">
                Explore Trends <i className="bi bi-arrow-right ms-1"></i>
              </Link>
            </div>
            <div className="card-body pt-2">
              <TrendLineChart data={trends?.daily_trends} height={290} />
            </div>
          </div>
        </div>

        <div className="col-12 col-xl-4">
          <HealthScoreGauge score={healthScore} status={healthStatus} />
        </div>
      </div>

      {/* Row 4: Action Items & Stock Ticker */}
      <div className="row g-3">
        {/* Automated Recommendations */}
        <div className="col-12 col-lg-7">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-2 d-flex justify-content-between align-items-center">
              <h5 className="fw-bold mb-0 text-dark">Automated Strategic Insights</h5>
              <Badge status={healthStatus} text={`${insights?.recommendations?.length || 0} Insights`} />
            </div>
            <div className="card-body p-0">
              <div className="list-group list-group-flush">
                {(insights?.recommendations || []).slice(0, 3).map((rec, idx) => (
                  <div key={idx} className="list-group-item p-3 border-light">
                    <div className="d-flex align-items-center justify-content-between mb-1">
                      <h6 className="fw-bold mb-0 text-dark">{rec.headline}</h6>
                      <Badge status={rec.priority} text={rec.priority} size="sm" />
                    </div>
                    <p className="text-muted small mb-0">{rec.detail}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Low Stock Watchlist */}
        <div className="col-12 col-lg-5">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-2 d-flex justify-content-between align-items-center">
              <h5 className="fw-bold mb-0 text-dark">Low-Stock Watchlist</h5>
              <Link to="/inventory" className="btn btn-sm btn-link text-decoration-none p-0">
                View All Stock ({lowStock.length})
              </Link>
            </div>
            <div className="card-body p-0">
              {lowStock.length === 0 ? (
                <div className="text-muted p-4 text-center small">All inventory levels are currently healthy.</div>
              ) : (
                <div className="table-responsive">
                  <table className="table table-hover align-middle mb-0 small">
                    <thead className="table-light">
                      <tr>
                        <th>SKU / Product</th>
                        <th className="text-center">Stock</th>
                        <th className="text-center">Threshold</th>
                        <th>Deficit</th>
                      </tr>
                    </thead>
                    <tbody>
                      {lowStock.slice(0, 4).map((item) => (
                        <tr key={item.id}>
                          <td>
                            <div className="fw-semibold text-dark">{item.sku}</div>
                            <div className="text-muted text-truncate" style={{ maxWidth: '160px' }}>
                              {item.product_name}
                            </div>
                          </td>
                          <td className="text-center">
                            <span className="badge bg-danger text-white">{item.stock_quantity}</span>
                          </td>
                          <td className="text-center text-muted">{item.reorder_level}</td>
                          <td>
                            <span className="text-danger fw-semibold">-{item.deficit} units</span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
