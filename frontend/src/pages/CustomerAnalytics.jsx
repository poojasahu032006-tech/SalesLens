import React, { useEffect, useState } from 'react';
import api from '../services/api';
import SegmentPieChart from '../components/charts/SegmentPieChart';
import CityBarChart from '../components/charts/CityBarChart';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import Badge from '../components/common/Badge';

export default function CustomerAnalytics() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [rfm, setRfm] = useState(null);
  const [custSummary, setCustSummary] = useState(null);
  const [pieMode, setPieMode] = useState('customer_count'); // or 'total_revenue'

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [rfmRes, sumRes] = await Promise.all([
        api.getRFMSegmentation(),
        api.getCustomerSummary(),
      ]);

      if (rfmRes.success) setRfm(rfmRes.data);
      if (sumRes.success) setCustSummary(sumRes.data);
    } catch (err) {
      setError(err.message || 'Failed to load customer analytics');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  if (loading) return <LoadingSpinner text="Computing RFM customer segmentation and behavioral metrics..." />;
  if (error) return <ErrorMessage message={error} onRetry={fetchData} />;

  const segments = rfm?.segments || [];
  const topCustomers = custSummary?.top_customers || [];
  const cityDist = custSummary?.city_distribution || [];
  const macroSummary = custSummary?.summary || {};

  return (
    <div className="container-fluid px-0">
      <div className="d-flex flex-wrap align-items-center justify-content-between mb-4 gap-2">
        <div>
          <h2 className="fw-bold mb-1 text-dark">Customer Intelligence & RFM Segmentation</h2>
          <p className="text-muted small mb-0">
            Explainable rule-based Recency, Frequency, and Monetary categorization driving customer retention.
          </p>
        </div>
        <button className="btn btn-sm btn-outline-secondary" onClick={fetchData}>
          <i className="bi bi-arrow-clockwise me-1"></i> Refresh Data
        </button>
      </div>

      {/* Row 1: Macro Customer Metrics */}
      <div className="row g-3 mb-4">
        <div className="col-6 col-md-3">
          <div className="card shadow-sm border-0 p-3">
            <span className="text-muted small fw-semibold text-uppercase">Total Customers</span>
            <h3 className="fw-bold my-1 text-dark">{macroSummary.total_registered_customers || 0}</h3>
            <span className="text-muted small">{macroSummary.active_paying_customers || 0} active purchasers</span>
          </div>
        </div>

        <div className="col-6 col-md-3">
          <div className="card shadow-sm border-0 p-3">
            <span className="text-muted small fw-semibold text-uppercase">Average Lifetime Value</span>
            <h3 className="fw-bold my-1 text-primary">${Number(macroSummary.average_customer_ltv || 0).toFixed(2)}</h3>
            <span className="text-muted small">Per registered customer</span>
          </div>
        </div>

        <div className="col-6 col-md-3">
          <div className="card shadow-sm border-0 p-3">
            <span className="text-muted small fw-semibold text-uppercase">Average Order Value</span>
            <h3 className="fw-bold my-1 text-success">${Number(macroSummary.average_order_value || 0).toFixed(2)}</h3>
            <span className="text-muted small">Basket size per checkout</span>
          </div>
        </div>

        <div className="col-6 col-md-3">
          <div className="card shadow-sm border-0 p-3">
            <span className="text-muted small fw-semibold text-uppercase">High-Value Cutoff</span>
            <h3 className="fw-bold my-1 text-dark">${Number(rfm?.summary?.high_value_threshold || 0).toFixed(2)}</h3>
            <span className="text-muted small">75th percentile spend tier</span>
          </div>
        </div>
      </div>

      {/* Row 2: RFM Segmentation Chart & Breakdown Cards */}
      <div className="row g-3 mb-4">
        <div className="col-12 col-xl-5">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-0 d-flex justify-content-between align-items-center">
              <div>
                <h5 className="fw-bold mb-0 text-dark">Segment Distribution</h5>
                <span className="text-muted small">Visualized by customer count or revenue</span>
              </div>
              <div className="btn-group btn-group-sm">
                <button
                  className={`btn ${pieMode === 'customer_count' ? 'btn-primary' : 'btn-outline-secondary'}`}
                  onClick={() => setPieMode('customer_count')}
                >
                  Count
                </button>
                <button
                  className={`btn ${pieMode === 'total_revenue' ? 'btn-primary' : 'btn-outline-secondary'}`}
                  onClick={() => setPieMode('total_revenue')}
                >
                  Revenue
                </button>
              </div>
            </div>
            <div className="card-body pt-2">
              <SegmentPieChart data={segments} height={290} dataKey={pieMode} />
            </div>
          </div>
        </div>

        <div className="col-12 col-xl-7">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-2">
              <h5 className="fw-bold mb-0 text-dark">RFM Behavioral Segment Profiles</h5>
              <span className="text-muted small">Deterministic business criteria for each cohort</span>
            </div>
            <div className="card-body p-0">
              <div className="table-responsive">
                <table className="table table-hover align-middle mb-0 small">
                  <thead className="table-light">
                    <tr>
                      <th>Segment</th>
                      <th className="text-center">Count</th>
                      <th className="text-end">Revenue Share</th>
                      <th className="text-center">Avg AOV</th>
                      <th className="text-center">Avg Recency</th>
                    </tr>
                  </thead>
                  <tbody>
                    {segments.map((s) => (
                      <tr key={s.segment}>
                        <td>
                          <div className="d-flex align-items-center">
                            <span
                              className="rounded-circle d-inline-block me-2"
                              style={{ width: '10px', height: '10px', backgroundColor: s.color }}
                            ></span>
                            <div>
                              <div className="fw-bold text-dark">{s.segment}</div>
                              <div className="text-muted" style={{ fontSize: '0.75rem' }}>
                                {s.description}
                              </div>
                            </div>
                          </div>
                        </td>
                        <td className="text-center">
                          <span className="fw-semibold">{s.customer_count}</span>
                          <span className="text-muted ms-1" style={{ fontSize: '0.75rem' }}>
                            ({s.customer_percentage}%)
                          </span>
                        </td>
                        <td className="text-end">
                          <div className="fw-bold text-dark">${Number(s.total_revenue).toLocaleString()}</div>
                          <div className="text-muted" style={{ fontSize: '0.75rem' }}>
                            {s.revenue_percentage}% of total
                          </div>
                        </td>
                        <td className="text-center">${Number(s.avg_order_value).toFixed(2)}</td>
                        <td className="text-center">{s.avg_recency_days} days</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Row 3: Top Customers Leaderboard & City Demographics */}
      <div className="row g-3">
        <div className="col-12 col-lg-7">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-2">
              <h5 className="fw-bold mb-0 text-dark">Top Customers Leaderboard</h5>
              <span className="text-muted small">Ranked by verified lifetime spend on completed transactions</span>
            </div>
            <div className="card-body p-0">
              <div className="table-responsive">
                <table className="table table-hover align-middle mb-0 small">
                  <thead className="table-light">
                    <tr>
                      <th>Customer Name</th>
                      <th>City</th>
                      <th className="text-center">Orders</th>
                      <th className="text-center">AOV</th>
                      <th className="text-end">Total Spend</th>
                    </tr>
                  </thead>
                  <tbody>
                    {topCustomers.slice(0, 8).map((c) => (
                      <tr key={c.customer_id}>
                        <td>
                          <div className="fw-semibold text-dark">{c.customer_name}</div>
                          <div className="text-muted small">{c.email}</div>
                        </td>
                        <td>{c.city}</td>
                        <td className="text-center">
                          <span className="badge bg-light text-dark border">{c.total_orders}</span>
                        </td>
                        <td className="text-center">${Number(c.average_order_value).toFixed(2)}</td>
                        <td className="text-end fw-bold text-dark">
                          ${Number(c.total_spend).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>

        <div className="col-12 col-lg-5">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-2">
              <h5 className="fw-bold mb-0 text-dark">Geographic City Penetration</h5>
              <span className="text-muted small">Revenue by metropolitan customer regions</span>
            </div>
            <div className="card-body p-2">
              <CityBarChart data={cityDist} height={320} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
