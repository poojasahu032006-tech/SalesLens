
import React, { useEffect, useState } from 'react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import Badge from '../components/common/Badge';

const initialForm = {
  name: '',
  sku: '',
  category_id: '',
  description: '',
  cost_price: '',
  unit_price: '',
  stock_quantity: '0',
  reorder_level: '10',
  is_active: true,
};

const normalizeBoolean = (value) => {
  return (
    value === true ||
    value === 1 ||
    value === '1' ||
    value === 'true'
  );
};

export default function Products() {
  const { user } = useAuth();
  const isAdmin = user?.role === 'admin';

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [selectedCat, setSelectedCat] = useState('');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [meta, setMeta] = useState({});
  const [selectedProduct, setSelectedProduct] = useState(null);

  const [showAddModal, setShowAddModal] = useState(false);
  const [editingProduct, setEditingProduct] = useState(null);
  const [form, setForm] = useState(initialForm);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');

  const fetchCategories = async () => {
    try {
      const res = await api.getCategories();

      if (res.success) {
        setCategories(res.data || []);
      }
    } catch (e) {
      console.error('Category loading error:', e);
    }
  };

  const fetchProducts = async () => {
    setLoading(true);
    setError(null);

    try {
      const params = { page, per_page: 10 };

      if (selectedCat) {
        params.category_id = selectedCat;
      }

      if (search.trim()) {
        params.search = search.trim();
      }

      const res = await api.getProducts(params);

      if (res.success) {
        setProducts(res.data || []);
        setMeta(res.meta || {});
      }
    } catch (err) {
      setError(err.message || 'Failed to fetch products.');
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

  const handleSearchSubmit = async (e) => {
    e.preventDefault();
    setPage(1);
    setLoading(true);
    setError(null);

    try {
      const params = { page: 1, per_page: 10 };

      if (selectedCat) {
        params.category_id = selectedCat;
      }

      if (search.trim()) {
        params.search = search.trim();
      }

      const res = await api.getProducts(params);

      if (res.success) {
        setProducts(res.data || []);
        setMeta(res.meta || {});
      }
    } catch (err) {
      setError(err.message || 'Search failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleFormChange = (e) => {
    const { name, value, type, checked } = e.target;

    setForm((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
  };

  const openAddModal = () => {
    setEditingProduct(null);
    setForm({ ...initialForm });
    setFormError('');
    setShowAddModal(true);
  };

  const openEditModal = (product) => {
    setEditingProduct(product);

    const matchingCategory = categories.find(
      (category) =>
        String(category.id) === String(product.category_id) ||
        category.name === product.category_name
    );

    setForm({
      name: product.name || '',
      sku: product.sku || '',
      category_id: String(
        product.category_id ?? matchingCategory?.id ?? ''
      ),
      description: product.description || '',
      cost_price: String(product.cost_price ?? ''),
      unit_price: String(product.unit_price ?? ''),
      stock_quantity: String(product.stock_quantity ?? 0),
      reorder_level: String(product.reorder_level ?? 10),
      is_active: normalizeBoolean(product.is_active),
    });

    setFormError('');
    setSelectedProduct(null);
    setShowAddModal(true);
  };

  const closeFormModal = () => {
    if (saving) return;

    setShowAddModal(false);
    setEditingProduct(null);
    setForm({ ...initialForm });
    setFormError('');
  };

  const handleSaveProduct = async (e) => {
    e.preventDefault();
    setFormError('');
    setSuccessMessage('');

    if (!form.name.trim() || !form.sku.trim() || !form.category_id) {
      setFormError('Please enter product name, SKU and category.');
      return;
    }

    if (
      form.cost_price === '' ||
      form.unit_price === '' ||
      !Number.isFinite(Number(form.cost_price)) ||
      !Number.isFinite(Number(form.unit_price)) ||
      Number(form.cost_price) < 0 ||
      Number(form.unit_price) <= 0
    ) {
      setFormError(
        'Cost price must be zero or more and selling price must be greater than zero.'
      );
      return;
    }

    if (
      form.stock_quantity === '' ||
      form.reorder_level === '' ||
      !Number.isInteger(Number(form.stock_quantity)) ||
      !Number.isInteger(Number(form.reorder_level)) ||
      Number(form.stock_quantity) < 0 ||
      Number(form.reorder_level) < 0
    ) {
      setFormError(
        'Stock quantity and reorder level must be non-negative whole numbers.'
      );
      return;
    }

    const payload = {
      name: form.name.trim(),
      sku: form.sku.trim(),
      category_id: Number(form.category_id),
      description: form.description.trim(),
      cost_price: Number(form.cost_price),
      unit_price: Number(form.unit_price),
      stock_quantity: Number(form.stock_quantity),
      reorder_level: Number(form.reorder_level),
      is_active: Boolean(form.is_active),
    };

    setSaving(true);

    try {
      let res;
      const wasEditing = Boolean(editingProduct);

      if (wasEditing) {
        res = await api.updateProduct(editingProduct.id, payload);
      } else {
        res = await api.createProduct(payload);
      }

      if (!res.success) {
        throw new Error(
          res.message ||
          (wasEditing
            ? 'Product update failed.'
            : 'Product creation failed.')
        );
      }

      setShowAddModal(false);
      setEditingProduct(null);
      setForm({ ...initialForm });
      setFormError('');

      setSuccessMessage(
        wasEditing
          ? 'Product updated successfully!'
          : 'Product created successfully!'
      );

      if (!wasEditing) {
        setSearch('');
        setSelectedCat('');
        setPage(1);

        const refreshed = await api.getProducts({
          page: 1,
          per_page: 10,
        });

        if (refreshed.success) {
          setProducts(refreshed.data || []);
          setMeta(refreshed.meta || {});
        }
      } else {
        await fetchProducts();
      }
    } catch (err) {
      setFormError(
        err.message ||
        (editingProduct
          ? 'Unable to update product.'
          : 'Unable to create product.')
      );
    } finally {
      setSaving(false);
    }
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

        {isAdmin && (
          <button
            className="btn btn-primary"
            onClick={openAddModal}
          >
            <i className="bi bi-plus-lg me-2"></i>
            Add Product
          </button>
        )}
      </div>

      {successMessage && (
        <div className="alert alert-success alert-dismissible fade show">
          {successMessage}
          <button
            type="button"
            className="btn-close"
            onClick={() => setSuccessMessage('')}
          ></button>
        </div>
      )}

      <div className="card shadow-sm border-0 mb-4 p-3">
        <form
          onSubmit={handleSearchSubmit}
          className="row g-2 align-items-center"
        >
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
              <option value="">
                All Product Categories ({categories.length})
              </option>

              {categories.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name} ({c.product_count} items)
                </option>
              ))}
            </select>
          </div>

          <div className="col-12 col-md-3 d-flex gap-2">
            <button
              type="submit"
              className="btn btn-sm btn-primary flex-grow-1"
            >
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
            <div className="text-center text-muted p-5">
              No products matched the filter criteria.
            </div>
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
                        <div
                          className="text-muted text-truncate"
                          style={{ maxWidth: '220px' }}
                        >
                          {p.description}
                        </div>
                      </td>

                      <td>
                        <span className="badge bg-light text-secondary border">
                          {p.category_name}
                        </span>
                      </td>

                      <td className="text-end text-muted">
                        ${Number(p.cost_price).toFixed(2)}
                      </td>

                      <td className="text-end fw-semibold text-dark">
                        ${Number(p.unit_price).toFixed(2)}
                      </td>

                      <td className="text-center">
                        <span className="badge bg-success-subtle text-success border border-success-subtle">
                          {p.profit_margin_pct}% ($
                          {Number(p.profit_margin_amount).toFixed(2)})
                        </span>
                      </td>

                      <td className="text-center fw-bold">
                        {p.stock_quantity}
                      </td>

                      <td className="text-center">
                        <Badge
                          status={p.stock_status}
                          text={String(p.stock_status || '').replace('_', ' ')}
                        />
                      </td>

                      <td className="text-center">
                        <div className="d-flex justify-content-center gap-1">
                          <button
                            className="btn btn-sm btn-outline-primary p-1 px-2"
                            onClick={() => setSelectedProduct(p)}
                          >
                            <i className="bi bi-eye me-1"></i>
                            Details
                          </button>

                          {isAdmin && (
                            <button
                              className="btn btn-sm btn-outline-warning p-1 px-2"
                              onClick={() => openEditModal(p)}
                            >
                              <i className="bi bi-pencil-square me-1"></i>
                              Edit
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {meta.total_pages > 1 && (
            <div className="d-flex justify-content-between align-items-center p-3 border-top">
              <span className="text-muted small">
                Showing {products.length} of {meta.total} records
              </span>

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

      {selectedProduct && (
        <div
          className="modal fade show d-block"
          tabIndex="-1"
          style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}
        >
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
                <p className="text-muted">
                  {selectedProduct.description}
                </p>

                <div className="row g-2 mb-3">
                  <div className="col-6">
                    <div className="p-2 bg-light rounded border">
                      <span className="text-muted small d-block">Cost Price</span>
                      <strong className="fs-6">
                        ${Number(selectedProduct.cost_price).toFixed(2)}
                      </strong>
                    </div>
                  </div>

                  <div className="col-6">
                    <div className="p-2 bg-light rounded border">
                      <span className="text-muted small d-block">
                        Unit Selling Price
                      </span>
                      <strong className="fs-6">
                        ${Number(selectedProduct.unit_price).toFixed(2)}
                      </strong>
                    </div>
                  </div>

                  <div className="col-6">
                    <div className="p-2 bg-light rounded border">
                      <span className="text-muted small d-block">
                        Unit Profit Margin
                      </span>
                      <strong className="fs-6 text-success">
                        {selectedProduct.profit_margin_pct}%
                      </strong>
                    </div>
                  </div>

                  <div className="col-6">
                    <div className="p-2 bg-light rounded border">
                      <span className="text-muted small d-block">
                        Warehouse Stock
                      </span>
                      <strong className="fs-6">
                        {selectedProduct.stock_quantity} units
                      </strong>
                    </div>
                  </div>
                </div>

                <div className="d-flex justify-content-between align-items-center text-muted">
                  <span>
                    Category: <strong>{selectedProduct.category_name}</strong>
                  </span>

                  <Badge
                    status={selectedProduct.stock_status}
                    text={selectedProduct.stock_status}
                  />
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

      {showAddModal && (
        <div
          className="modal fade show d-block"
          tabIndex="-1"
          style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}
        >
          <div className="modal-dialog modal-lg modal-dialog-centered modal-dialog-scrollable">
            <div className="modal-content shadow border-0">
              <form onSubmit={handleSaveProduct}>
                <div className="modal-header">
                  <h5 className="modal-title fw-bold">
                    {editingProduct ? 'Edit Product' : 'Add New Product'}
                  </h5>

                  <button
                    type="button"
                    className="btn-close"
                    disabled={saving}
                    onClick={closeFormModal}
                  ></button>
                </div>

                <div className="modal-body">
                  {formError && (
                    <div className="alert alert-danger">
                      {formError}
                    </div>
                  )}

                  <div className="row g-3">
                    <div className="col-md-6">
                      <label className="form-label">Product Name *</label>
                      <input
                        className="form-control"
                        name="name"
                        value={form.name}
                        onChange={handleFormChange}
                        required
                      />
                    </div>

                    <div className="col-md-6">
                      <label className="form-label">SKU *</label>
                      <input
                        className="form-control"
                        name="sku"
                        value={form.sku}
                        onChange={handleFormChange}
                        required
                      />
                    </div>

                    <div className="col-md-6">
                      <label className="form-label">Category *</label>
                      <select
                        className="form-select"
                        name="category_id"
                        value={form.category_id}
                        onChange={handleFormChange}
                        required
                      >
                        <option value="">Select category</option>

                        {categories.map((category) => (
                          <option key={category.id} value={category.id}>
                            {category.name}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div className="col-md-6">
                      <label className="form-label">Description</label>
                      <input
                        className="form-control"
                        name="description"
                        value={form.description}
                        onChange={handleFormChange}
                      />
                    </div>

                    <div className="col-md-6">
                      <label className="form-label">Cost Price *</label>
                      <input
                        type="number"
                        min="0"
                        step="0.01"
                        className="form-control"
                        name="cost_price"
                        value={form.cost_price}
                        onChange={handleFormChange}
                        required
                      />
                    </div>

                    <div className="col-md-6">
                      <label className="form-label">Selling Price *</label>
                      <input
                        type="number"
                        min="0.01"
                        step="0.01"
                        className="form-control"
                        name="unit_price"
                        value={form.unit_price}
                        onChange={handleFormChange}
                        required
                      />
                    </div>

                    <div className="col-md-6">
                      <label className="form-label">Stock Quantity</label>
                      <input
                        type="number"
                        min="0"
                        step="1"
                        className="form-control"
                        name="stock_quantity"
                        value={form.stock_quantity}
                        onChange={handleFormChange}
                      />
                    </div>

                    <div className="col-md-6">
                      <label className="form-label">Reorder Level</label>
                      <input
                        type="number"
                        min="0"
                        step="1"
                        className="form-control"
                        name="reorder_level"
                        value={form.reorder_level}
                        onChange={handleFormChange}
                      />
                    </div>

                    <div className="col-12">
                      <div className="form-check">
                        <input
                          type="checkbox"
                          className="form-check-input"
                          id="productActive"
                          name="is_active"
                          checked={Boolean(form.is_active)}
                          onChange={handleFormChange}
                        />

                        <label
                          className="form-check-label"
                          htmlFor="productActive"
                        >
                          Active product
                        </label>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="modal-footer">
                  <button
                    type="button"
                    className="btn btn-outline-secondary"
                    disabled={saving}
                    onClick={closeFormModal}
                  >
                    Cancel
                  </button>

                  <button
                    type="submit"
                    className="btn btn-primary"
                    disabled={saving}
                  >
                    {saving
                      ? 'Saving...'
                      : editingProduct
                        ? 'Update Product'
                        : 'Save Product'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
