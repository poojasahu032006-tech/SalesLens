import React, { useEffect, useState } from 'react';
import api from '../services/api';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import StatCard from '../components/common/StatCard';
import Badge from '../components/common/Badge';

export default function Inventory() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [inventory, setInventory] = useState([]);
  const [summary, setSummary] = useState(null);
  const [lowStockOnly, setLowStockOnly] = useState(false);
  const [page, setPage] = useState(1);
  const [meta, setMeta] = useState({});

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [invRes, sumRes] = await Promise.all([
        api.getInventory({
          page,
          per_page: 10,
          low_stock_only: lowStockOnly ? 'true' : 'false',
        }),
        api.getInventorySummary(),
      ]);

      if (invRes.success) {
        setInventory(invRes.data || []);
        setMeta(invRes.meta || {});
      }
      if (sumRes.success) setSummary(sumRes.data);
    } catch (err) {
      setError(err.message || 'Failed to fetch inventory records');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [page, lowStockOnly]);

  return (
    <div className="container-fluid px-0">
      <div className="d-flex flex-wrap align-items-center justify-content-between mb-4 gap-2">
        <div>
          <h2 className="fw-bold mb-1 text-dark">Inventory & Stock Management</h2>
          <p className="text-muted small mb-0">
            Real-time warehouse stock tracking, threshold alerts, and reorder levels.
          </p>
        </div>
        <div className="d-flex gap-2">
          <button
            className={`btn btn-sm ${lowStockOnly ? 'btn-danger' : 'btn-outline-danger'}`}
            onClick={() => {
              setLowStockOnly(!lowStockOnly);
              setPage(1);
            }}
          >
            <i className="bi bi-exclamation-triangle me-1"></i>
            {lowStockOnly ? 'Showing Low Stock Only' : 'Filter Low Stock Items'}
          </button>
          <button className="btn btn-sm btn-outline-secondary" onClick={fetchData}>
            <i className="bi bi-arrow-clockwise me-1"></i> Refresh
          </button>
        </div>
      </div>

      {/* Row 1: Stock Summary Cards */}
      <div className="row g-3 mb-4">
        <div className="col-6 col-md-3">
          <StatCard
            title="Total Units In Stock"
            value={Number(summary?.total_units_in_stock || 0).toLocaleString()}
            subtext="Across all tracked SKUs"
            icon="bi-box-seam"
          />
        </div>
        <div className="col-6 col-md-3">
          <StatCard
            title="Healthy Stock Items"
            value={summary?.healthy_stock_count || 0}
            subtext="Above reorder threshold"
            icon="bi-check-circle"
            badgeText="Optimal"
            badgeType="success"
            iconBg="success-subtle"
            iconColor="success"
          />
        </div>
        <div className="col-6 col-md-3">
          <StatCard
            title="Low-Stock Deficit"
            value={summary?.low_stock_count || 0}
            subtext="At or below reorder level"
            icon="bi-exclamation-triangle"
            badgeText={summary?.low_stock_count > 0 ? 'Urgent Restock' : 'None'}
            badgeType="danger"
            iconBg="danger-subtle"
            iconColor="danger"
          />
        </div>
        <div className="col-6 col-md-3">
          <StatCard
            title="Out of Stock Items"
            value={summary?.out_of_stock_count || 0}
            subtext="Zero physical inventory"
            icon="bi-x-circle"
            badgeText={summary?.out_of_stock_count > 0 ? 'Critical' : 'Clear'}
            badgeType={summary?.out_of_stock_count > 0 ? 'danger' : 'success'}
          />
        </div>
      </div>

      {/* Row 2: Inventory Table */}
      <div className="card shadow-sm border-0 mb-4">
        <div className="card-header bg-white border-0 pt-3 pb-2 d-flex justify-content-between align-items-center">
          <h5 className="fw-bold mb-0 text-dark">
            {lowStockOnly ? 'Low Stock Watchlist' : 'Warehouse Inventory Records'}
          </h5>
          <span className="text-muted small">Showing Page {meta.page || 1} of {meta.total_pages || 1}</span>
        </div>
        <div className="card-body p-0">
          {loading ? (
            <LoadingSpinner text="Fetching inventory records..." />
          ) : error ? (
            <div className="p-3">
              <ErrorMessage message={error} onRetry={fetchData} />
            </div>
          ) : inventory.length === 0 ? (
            <div className="text-center text-muted p-5">No inventory records found.</div>
          ) : (
            <div className="table-responsive">
              <table className="table table-hover align-middle mb-0 small">
                <thead className="table-light">
                  <tr>
                    <th>SKU</th>
                    <th>Product Name</th>
                    <th>Category</th>
                    <th className="text-center">Stock Quantity</th>
                    <th className="text-center">Reorder Threshold</th>
                    <th className="text-center">Status</th>
                    <th>Last Restocked</th>
                  </tr>
                </thead>
                <tbody>
                  {inventory.map((item) => (
                    <tr key={item.id} className={item.stock_status === 'LOW_STOCK' ? 'table-warning-subtle' : ''}>
                      <td className="fw-bold text-dark">{item.sku}</td>
                      <td className="fw-semibold text-secondary">{item.product_name}</td>
                      <td>
                        <span className="badge bg-light text-secondary border">{item.category_name}</span>
                      </td>
                      <td className="text-center">
                        <span className={`fw-bold fs-6 ${item.stock_quantity <= item.reorder_level ? 'text-danger' : 'text-dark'}`}>
                          {item.stock_quantity}
                        </span>
                      </td>
                      <td className="text-center text-muted">{item.reorder_level} units</td>
                      <td className="text-center">
                        <Badge status={item.stock_status} text={item.stock_status.replace('_', ' ')} />
                      </td>
                      <td className="text-muted">
                        {item.last_restocked_at ? new Date(item.last_restocked_at).toLocaleDateString() : 'N/A'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* Pagination Controls */}
          {meta.total_pages > 1 && (
            <div className="d-flex justify-content-between align-items-center p-3 border-top">
              <span className="text-muted small">Total: {meta.total} records</span>
              <div className="btn-group btn-group-sm">
                <button
                  className="btn btn-outline-secondary"
                  disabled={page <= 1}
                  onClick={() => setPage(page - 1)}
                >
                  Previous
                </button>
                <button
                  className="btn btn-outline-secondary"
                  disabled={page >= meta.total_pages}
                  onClick={() => setPage(page + 1)}
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
