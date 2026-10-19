import React, { useEffect, useState } from 'react';
import api from '../services/api';
import TrendLineChart from '../components/charts/TrendLineChart';
import CityBarChart from '../components/charts/CityBarChart';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import StatCard from '../components/common/StatCard';

export default function SalesAnalytics() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [trends, setTrends] = useState(null);
  const [citySales, setCitySales] = useState([]);
  const [daysWindow, setDaysWindow] = useState(90);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [trendRes, cityRes] = await Promise.all([
        api.getSalesTrends(daysWindow),
        api.getSalesByCity(),
      ]);

      if (trendRes.success) setTrends(trendRes.data);
      if (cityRes.success) setCitySales(cityRes.data || []);
    } catch (err) {
      setError(err.message || 'Failed to load sales analytics');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [daysWindow]);

  if (loading) return <LoadingSpinner text="Computing time-series trends and sales velocity..." />;
  if (error) return <ErrorMessage message={error} onRetry={fetchData} />;

  const velocity = trends?.velocity || {};
  const monthly = trends?.monthly_trends || [];

  return (
    <div className="container-fluid px-0">
      <div className="d-flex flex-wrap align-items-center justify-content-between mb-4 gap-2">
        <div>
          <h2 className="fw-bold mb-1 text-dark">Sales Velocity & Trend Analytics</h2>
          <p className="text-muted small mb-0">
            Multi-period moving averages, regional geographic demand, and period-over-period growth velocity.
          </p>
        </div>

        {/* Time Window Filter */}
        <div className="btn-group shadow-sm" role="group">
          {[30, 60, 90, 180].map((d) => (
            <button
              key={d}
              type="button"
              className={`btn btn-sm ${daysWindow === d ? 'btn-primary' : 'btn-outline-secondary'}`}
              onClick={() => setDaysWindow(d)}
            >
              Last {d} Days
            </button>
          ))}
        </div>
      </div>

      {/* Row 1: Velocity KPIs */}
      <div className="row g-3 mb-4">
        <div className="col-12 col-md-4">
          <StatCard
            title="Trailing 7-Day Revenue"
            value={`$${Number(velocity.trailing_7d_revenue || 0).toLocaleString()}`}
            subtext={`Prior period: $${Number(velocity.prior_7d_revenue || 0).toLocaleString()}`}
            icon="bi-speedometer"
            badgeText={`${velocity.wow_growth_pct > 0 ? '+' : ''}${velocity.wow_growth_pct}% WoW`}
            badgeType={velocity.wow_growth_pct >= 0 ? 'success' : 'danger'}
          />
        </div>

        <div className="col-12 col-md-4">
          <StatCard
            title="Trailing 30-Day Revenue"
            value={`$${Number(velocity.trailing_30d_revenue || 0).toLocaleString()}`}
            subtext={`Prior period: $${Number(velocity.prior_30d_revenue || 0).toLocaleString()}`}
            icon="bi-calendar-check"
            badgeText={`${velocity.mom_30d_growth_pct > 0 ? '+' : ''}${velocity.mom_30d_growth_pct}% MoM`}
            badgeType={velocity.mom_30d_growth_pct >= 0 ? 'success' : 'danger'}
          />
        </div>

        <div className="col-12 col-md-4">
          <StatCard
            title="Sales Momentum Status"
            value={velocity.velocity_status || 'STABLE'}
            subtext="Calculated from rolling revenue velocity"
            icon="bi-activity"
            badgeText={velocity.velocity_status}
            badgeType={velocity.velocity_status === 'ACCELERATING' ? 'success' : (velocity.velocity_status === 'DECELERATING' ? 'danger' : 'info')}
          />
        </div>
      </div>

      {/* Row 2: Daily Sales Trajectory & City Breakdown */}
      <div className="row g-3 mb-4">
        <div className="col-12 col-xl-8">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-0">
              <h5 className="fw-bold mb-0 text-dark">Daily Sales Trend (Last {daysWindow} Days)</h5>
              <span className="text-muted small">Daily revenue volume with net profit tracking</span>
            </div>
            <div className="card-body pt-2">
              <TrendLineChart data={trends?.daily_trends} height={320} />
            </div>
          </div>
        </div>

        <div className="col-12 col-xl-4">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-0">
              <h5 className="fw-bold mb-0 text-dark">City-wise Revenue</h5>
              <span className="text-muted small">Top metropolitan markets ranked</span>
            </div>
            <div className="card-body pt-2">
              <CityBarChart data={citySales} height={320} />
            </div>
          </div>
        </div>
      </div>

      {/* Row 3: Monthly Historical Table with MoM Growth */}
      <div className="card shadow-sm border-0 mb-4">
        <div className="card-header bg-white border-0 pt-3 pb-2">
          <h5 className="fw-bold mb-0 text-dark">Monthly Performance Breakdown (12-Month History)</h5>
          <span className="text-muted small">Evaluated via Pandas time-series resample and percentage changes</span>
        </div>
        <div className="card-body p-0">
          <div className="table-responsive">
            <table className="table table-hover align-middle mb-0 small">
              <thead className="table-light">
                <tr>
                  <th>Period (YYYY-MM)</th>
                  <th className="text-center">Orders</th>
                  <th className="text-end">Gross Revenue</th>
                  <th className="text-end">Net Profit</th>
                  <th className="text-center">Profit Margin</th>
                  <th className="text-center">Average Order Value</th>
                  <th className="text-end">MoM Growth</th>
                </tr>
              </thead>
              <tbody>
                {monthly.map((m) => (
                  <tr key={m.year_month}>
                    <td className="fw-semibold text-dark">{m.year_month}</td>
                    <td className="text-center">{m.order_count}</td>
                    <td className="text-end fw-semibold">${Number(m.revenue).toLocaleString()}</td>
                    <td className="text-end text-success fw-semibold">${Number(m.profit).toLocaleString()}</td>
                    <td className="text-center">
                      <span className="badge bg-success-subtle text-success border border-success-subtle">
                        {m.margin_pct}%
                      </span>
                    </td>
                    <td className="text-center">${Number(m.avg_order_value).toFixed(2)}</td>
                    <td className="text-end">
                      <span
                        className={`fw-semibold ${
                          m.mom_revenue_growth_pct > 0
                            ? 'text-success'
                            : m.mom_revenue_growth_pct < 0
                            ? 'text-danger'
                            : 'text-muted'
                        }`}
                      >
                        {m.mom_revenue_growth_pct > 0 ? '+' : ''}
                        {m.mom_revenue_growth_pct}%
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
