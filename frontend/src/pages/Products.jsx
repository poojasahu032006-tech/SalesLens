import React, { useEffect, useState } from 'react';
import api from '../services/api';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import Badge from '../components/common/Badge';

export default function Products() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [selectedCat, setSelectedCat] = useState('');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [meta, setMeta] = useState({});
  const [selectedProduct, setSelectedProduct] = useState(null);

  const fetchCategories = async () => {
    try {
      const res = await api.getCategories();
      if (res.success) setCategories(res.data || []);
    } catch (e) {
      console.error(e);
    }
  };

  const fetchProducts = async () => {
    setLoading(true);
    setError(null);
    try {
      const params = {
        page,
        per_page: 10,
      };
      if (selectedCat) params.category_id = selectedCat;
      if (search.trim()) params.search = search.trim();

      const res = await api.getProducts(params);
      if (res.success) {
        setProducts(res.data || []);
        setMeta(res.meta || {});
      }
    } catch (err) {
      setError(err.message || 'Failed to fetch products');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCategories();
  }, []);

  useEffect(() => {
    fetchProducts();
  }, [page, selectedCat]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchProducts();
  };

  return (
    <div className="container-fluid px-0">
      <div className="d-flex flex-wrap align-items-center justify-content-between mb-4 gap-2">
        <div>
          <h2 className="fw-bold mb-1 text-dark">Products Catalog</h2>
          <p className="text-muted small mb-0">
            Unit costs, catalog prices, realized margins, and stock availability.
          </p>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="card shadow-sm border-0 mb-4 p-3">
        <form onSubmit={handleSearchSubmit} className="row g-2 align-items-center">
          <div className="col-12 col-md-5">
            <div className="input-group input-group-sm">
              <span className="input-group-text bg-white border-end-0">
                <i className="bi bi-search text-muted"></i>
              </span>
              <input
                type="text"
                className="form-control border-start-0 ps-0"
                placeholder="Search by product name or SKU..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
          </div>

          <div className="col-12 col-md-4">
            <select
              className="form-select form-select-sm"
              value={selectedCat}
              onChange={(e) => {
                setSelectedCat(e.target.value);
                setPage(1);
              }}
            >
              <option value="">All Product Categories ({categories.length})</option>
              {categories.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name} ({c.product_count} items)
                </option>
              ))}
            </select>
          </div>

          <div className="col-12 col-md-3 d-flex gap-2">
            <button type="submit" className="btn btn-sm btn-primary flex-grow-1">
              Filter
            </button>
            <button
              type="button"
              className="btn btn-sm btn-outline-secondary"
              onClick={() => {
                setSearch('');
                setSelectedCat('');
                setPage(1);
              }}
            >
              Reset
            </button>
          </div>
        </form>
      </div>

      {/* Products Table */}
      <div className="card shadow-sm border-0 mb-4">
        <div className="card-header bg-white border-0 pt-3 pb-2 d-flex justify-content-between align-items-center">
          <h5 className="fw-bold mb-0 text-dark">Active SKUs</h5>
          <span className="text-muted small">
            Page {meta.page || 1} of {meta.total_pages || 1} ({meta.total || 0} items)
          </span>
        </div>

        <div className="card-body p-0">
          {loading ? (
            <LoadingSpinner text="Loading product records..." />
          ) : error ? (
            <div className="p-3">
              <ErrorMessage message={error} onRetry={fetchProducts} />
            </div>
          ) : products.length === 0 ? (
            <div className="text-center text-muted p-5">No products matched the filter criteria.</div>
          ) : (
            <div className="table-responsive">
              <table className="table table-hover align-middle mb-0 small">
                <thead className="table-light">
                  <tr>
                    <th>SKU</th>
                    <th>Product Name</th>
                    <th>Category</th>
                    <th className="text-end">Cost Price</th>
                    <th className="text-end">Selling Price</th>
                    <th className="text-center">Catalog Margin</th>
                    <th className="text-center">Stock</th>
                    <th className="text-center">Status</th>
                    <th className="text-center">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {products.map((p) => (
                    <tr key={p.id}>
                      <td className="fw-bold text-dark">{p.sku}</td>
                      <td>
                        <div className="fw-semibold text-dark">{p.name}</div>
                        <div className="text-muted text-truncate" style={{ maxWidth: '220px' }}>
                          {p.description}
                        </div>
                      </td>
                      <td>
                        <span className="badge bg-light text-secondary border">{p.category_name}</span>
                      </td>
                      <td className="text-end text-muted">${Number(p.cost_price).toFixed(2)}</td>
                      <td className="text-end fw-semibold text-dark">${Number(p.unit_price).toFixed(2)}</td>
                      <td className="text-center">
                        <span className="badge bg-success-subtle text-success border border-success-subtle">
                          {p.profit_margin_pct}% (${Number(p.profit_margin_amount).toFixed(2)})
                        </span>
                      </td>
                      <td className="text-center fw-bold">{p.stock_quantity}</td>
                      <td className="text-center">
                        <Badge status={p.stock_status} text={p.stock_status.replace('_', ' ')} />
                      </td>
                      <td className="text-center">
                        <button
                          className="btn btn-sm btn-outline-primary p-1 px-2"
                          onClick={() => setSelectedProduct(p)}
                        >
                          <i className="bi bi-eye me-1"></i> Details
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* Pagination */}
          {meta.total_pages > 1 && (
            <div className="d-flex justify-content-between align-items-center p-3 border-top">
              <span className="text-muted small">Showing {products.length} of {meta.total} records</span>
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

      {/* Product Detail Modal */}
      {selectedProduct && (
        <div className="modal fade show d-block" tabIndex="-1" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}>
          <div className="modal-dialog modal-dialog-centered">
            <div className="modal-content shadow border-0">
              <div className="modal-header">
                <h5 className="modal-title fw-bold text-dark">
                  [{selectedProduct.sku}] {selectedProduct.name}
                </h5>
                <button
                  type="button"
                  className="btn-close"
                  onClick={() => setSelectedProduct(null)}
                ></button>
              </div>
              <div className="modal-body small">
                <p className="text-muted">{selectedProduct.description}</p>
                <div className="row g-2 mb-3">
                  <div className="col-6">
                    <div className="p-2 bg-light rounded border">
                      <span className="text-muted small d-block">Cost Price</span>
                      <strong className="fs-6">${Number(selectedProduct.cost_price).toFixed(2)}</strong>
                    </div>
                  </div>
                  <div className="col-6">
                    <div className="p-2 bg-light rounded border">
                      <span className="text-muted small d-block">Unit Selling Price</span>
                      <strong className="fs-6">${Number(selectedProduct.unit_price).toFixed(2)}</strong>
                    </div>
                  </div>
                  <div className="col-6">
                    <div className="p-2 bg-light rounded border">
                      <span className="text-muted small d-block">Unit Profit Margin</span>
                      <strong className="fs-6 text-success">{selectedProduct.profit_margin_pct}%</strong>
                    </div>
                  </div>
                  <div className="col-6">
                    <div className="p-2 bg-light rounded border">
                      <span className="text-muted small d-block">Warehouse Stock</span>
                      <strong className="fs-6">{selectedProduct.stock_quantity} units</strong>
                    </div>
                  </div>
                </div>
                <div className="d-flex justify-content-between align-items-center text-muted">
                  <span>Category: <strong>{selectedProduct.category_name}</strong></span>
                  <Badge status={selectedProduct.stock_status} text={selectedProduct.stock_status} />
                </div>
              </div>
              <div className="modal-footer py-2">
                <button
                  type="button"
                  className="btn btn-sm btn-secondary"
                  onClick={() => setSelectedProduct(null)}
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
