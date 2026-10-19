import React, { useEffect, useState } from 'react';
import api from '../services/api';
import CategoryBarChart from '../components/charts/CategoryBarChart';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import StatCard from '../components/common/StatCard';
import Badge from '../components/common/Badge';

export default function ProductAnalytics() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [profitability, setProfitability] = useState(null);
  const [discounts, setDiscounts] = useState(null);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [profRes, discRes] = await Promise.all([
        api.getProductProfitability(),
        api.getDiscountEffectiveness(),
      ]);

      if (profRes.success) setProfitability(profRes.data);
      if (discRes.success) setDiscounts(discRes.data);
    } catch (err) {
      setError(err.message || 'Failed to load product profitability data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  if (loading) return <LoadingSpinner text="Analyzing unit economics, profit margins, and discount impact..." />;
  if (error) return <ErrorMessage message={error} onRetry={fetchData} />;

  const summary = profitability?.summary || {};
  const topProfitable = profitability?.top_profitable || [];
  const weakMargins = profitability?.weak_margins || [];
  const categories = profitability?.category_profitability || [];
  const discSummary = discounts?.summary || {};
  const discTiers = discounts?.discount_tiers || [];

  return (
    <div className="container-fluid px-0">
      <div className="d-flex flex-wrap align-items-center justify-content-between mb-4 gap-2">
        <div>
          <h2 className="fw-bold mb-1 text-dark">Product Profitability & Unit Economics</h2>
          <p className="text-muted small mb-0">
            Realized margins, catalog vs discount erosion, and portfolio performance analysis.
          </p>
        </div>
        <button className="btn btn-sm btn-outline-secondary" onClick={fetchData}>
          <i className="bi bi-arrow-clockwise me-1"></i> Refresh Metrics
        </button>
      </div>

      {/* Row 1: Macro Portfolio Metrics */}
      <div className="row g-3 mb-4">
        <div className="col-6 col-md-3">
          <StatCard
            title="Portfolio Gross Revenue"
            value={`$${Number(summary.total_revenue || 0).toLocaleString()}`}
            subtext={`${summary.total_units_sold || 0} total units sold`}
            icon="bi-cash"
          />
        </div>
        <div className="col-6 col-md-3">
          <StatCard
            title="Net Profit Realized"
            value={`$${Number(summary.total_profit || 0).toLocaleString()}`}
            subtext="After unit product costs"
            icon="bi-graph-up-arrow"
            badgeText={`${summary.overall_profit_margin_pct || 0}% Margin`}
            badgeType="success"
            iconBg="success-subtle"
            iconColor="success"
          />
        </div>
        <div className="col-6 col-md-3">
          <StatCard
            title="Discount Deductions"
            value={`$${Number(discSummary.total_discounts_given || 0).toLocaleString()}`}
            subtext={`Overall rate: ${discSummary.overall_discount_rate_pct || 0}%`}
            icon="bi-tags"
            badgeText={`-${discSummary.margin_eroded_by_discounts_pct || 0}% Margin`}
            badgeType="warning"
            iconBg="warning-subtle"
            iconColor="warning"
          />
        </div>
        <div className="col-6 col-md-3">
          <StatCard
            title="Active Catalog SKUs"
            value={summary.total_products_analyzed || 0}
            subtext="Tracked across 5 categories"
            icon="bi-boxes"
          />
        </div>
      </div>

      {/* Row 2: Category Profitability Chart & Discount Elasticity */}
      <div className="row g-3 mb-4">
        <div className="col-12 col-xl-7">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-0">
              <h5 className="fw-bold mb-0 text-dark">Revenue & Profit by Category</h5>
              <span className="text-muted small">Category performance comparison across sales volume</span>
            </div>
            <div className="card-body pt-2">
              <CategoryBarChart data={categories} height={320} />
            </div>
          </div>
        </div>

        <div className="col-12 col-xl-5">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-2">
              <h5 className="fw-bold mb-0 text-dark">Discount Depth vs Realized Margin</h5>
              <span className="text-muted small">Impact of discounting on profitability tiers</span>
            </div>
            <div className="card-body p-0">
              <div className="table-responsive">
                <table className="table table-hover align-middle mb-0 small">
                  <thead className="table-light">
                    <tr>
                      <th>Discount Tier</th>
                      <th className="text-center">Units</th>
                      <th className="text-end">Revenue</th>
                      <th className="text-center">Realized Margin</th>
                    </tr>
                  </thead>
                  <tbody>
                    {discTiers.map((tier) => (
                      <tr key={tier.discount_tier}>
                        <td className="fw-semibold text-dark">{tier.discount_tier}</td>
                        <td className="text-center">{tier.units_sold}</td>
                        <td className="text-end">${Number(tier.net_revenue).toLocaleString()}</td>
                        <td className="text-center">
                          <span
                            className={`badge ${
                              tier.realized_margin_pct >= 50
                                ? 'bg-success-subtle text-success'
                                : tier.realized_margin_pct >= 40
                                ? 'bg-warning-subtle text-warning'
                                : 'bg-danger-subtle text-danger'
                            } border`}
                          >
                            {tier.realized_margin_pct}%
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
      </div>

      {/* Row 3: Top Profit Generators vs Weak Margin Watchlist */}
      <div className="row g-3">
        {/* Top Profitable */}
        <div className="col-12 col-lg-6">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-2">
              <h5 className="fw-bold mb-0 text-dark">Top 5 Profit Generating Products</h5>
              <span className="text-muted small">Highest absolute net dollar return</span>
            </div>
            <div className="card-body p-0">
              <div className="table-responsive">
                <table className="table table-hover align-middle mb-0 small">
                  <thead className="table-light">
                    <tr>
                      <th>SKU / Product</th>
                      <th className="text-center">Units</th>
                      <th className="text-end">Total Profit</th>
                      <th className="text-center">Margin %</th>
                    </tr>
                  </thead>
                  <tbody>
                    {topProfitable.slice(0, 5).map((p) => (
                      <tr key={p.product_id}>
                        <td>
                          <div className="fw-semibold text-dark">{p.sku}</div>
                          <div className="text-muted text-truncate" style={{ maxWidth: '200px' }}>
                            {p.product_name}
                          </div>
                        </td>
                        <td className="text-center">{p.units_sold}</td>
                        <td className="text-end fw-bold text-success">
                          ${Number(p.total_profit).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </td>
                        <td className="text-center">
                          <span className="badge bg-success-subtle text-success border border-success-subtle">
                            {p.realized_margin_pct}%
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

        {/* Weak Margin Items */}
        <div className="col-12 col-lg-6">
          <div className="card shadow-sm border-0 h-100">
            <div className="card-header bg-white border-0 pt-3 pb-2">
              <h5 className="fw-bold mb-0 text-dark">Margin Compression Watchlist</h5>
              <span className="text-muted small">Products with lowest margin return due to discounts or cost structure</span>
            </div>
            <div className="card-body p-0">
              <div className="table-responsive">
                <table className="table table-hover align-middle mb-0 small">
                  <thead className="table-light">
                    <tr>
                      <th>SKU / Product</th>
                      <th className="text-end">Cost / Price</th>
                      <th className="text-end">Discounts</th>
                      <th className="text-center">Realized Margin</th>
                    </tr>
                  </thead>
                  <tbody>
                    {weakMargins.slice(0, 5).map((p) => (
                      <tr key={p.product_id}>
                        <td>
                          <div className="fw-semibold text-dark">{p.sku}</div>
                          <div className="text-muted text-truncate" style={{ maxWidth: '190px' }}>
                            {p.product_name}
                          </div>
                        </td>
                        <td className="text-end text-muted">
                          ${Number(p.cost_price).toFixed(2)} / ${Number(p.unit_price).toFixed(2)}
                        </td>
                        <td className="text-end text-warning">
                          ${Number(p.total_discounts).toFixed(2)}
                        </td>
                        <td className="text-center">
                          <span className="badge bg-warning-subtle text-warning border border-warning-subtle">
                            {p.realized_margin_pct}%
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
      </div>
    </div>
  );
}
