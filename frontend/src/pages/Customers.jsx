import React, { useEffect, useState } from 'react';
import api from '../services/api';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import Badge from '../components/common/Badge';

export default function Customers() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [customers, setCustomers] = useState([]);
  const [city, setCity] = useState('');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [meta, setMeta] = useState({});
  const [selectedCustomer, setSelectedCustomer] = useState(null);
  const [customerOrders, setCustomerOrders] = useState([]);
  const [loadingOrders, setLoadingOrders] = useState(false);

  const citiesList = [
    'Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Pune',
    'Chennai', 'Kolkata', 'Ahmedabad', 'Jaipur', 'Chandigarh'
  ];

  const fetchCustomers = async () => {
    setLoading(true);
    setError(null);
    try {
      const params = {
        page,
        per_page: 10,
      };
      if (city) params.city = city;
      if (search.trim()) params.search = search.trim();

      const res = await api.getCustomers(params);
      if (res.success) {
        setCustomers(res.data || []);
        setMeta(res.meta || {});
      }
    } catch (err) {
      setError(err.message || 'Failed to fetch customer records');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCustomers();
  }, [page, city]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchCustomers();
  };

  const handleViewCustomer = async (cust) => {
    setSelectedCustomer(cust);
    setLoadingOrders(true);
    try {
      const res = await api.getCustomerById(cust.id);
      if (res.success) {
        setCustomerOrders(res.data?.recent_orders || []);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingOrders(false);
    }
  };

  return (
    <div className="container-fluid px-0">
      <div className="d-flex flex-wrap align-items-center justify-content-between mb-4 gap-2">
        <div>
          <h2 className="fw-bold mb-1 text-dark">Customers Directory</h2>
          <p className="text-muted small mb-0">
            Consumer demographics, lifetime value, transaction history, and regional distribution.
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
                placeholder="Search by customer name or email..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
          </div>

          <div className="col-12 col-md-4">
            <select
              className="form-select form-select-sm"
              value={city}
              onChange={(e) => {
                setCity(e.target.value);
                setPage(1);
              }}
            >
              <option value="">All Metropolitan Cities</option>
              {citiesList.map((c) => (
                <option key={c} value={c}>{c}</option>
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
                setCity('');
                setPage(1);
              }}
            >
              Reset
            </button>
          </div>
        </form>
      </div>

      {/* Customers Table */}
      <div className="card shadow-sm border-0 mb-4">
        <div className="card-header bg-white border-0 pt-3 pb-2 d-flex justify-content-between align-items-center">
          <h5 className="fw-bold mb-0 text-dark">Registered Accounts</h5>
          <span className="text-muted small">
            Page {meta.page || 1} of {meta.total_pages || 1} ({meta.total || 0} customers)
          </span>
        </div>

        <div className="card-body p-0">
          {loading ? (
            <LoadingSpinner text="Fetching customer directory..." />
          ) : error ? (
            <div className="p-3">
              <ErrorMessage message={error} onRetry={fetchCustomers} />
            </div>
          ) : customers.length === 0 ? (
            <div className="text-center text-muted p-5">No customer profiles match your search criteria.</div>
          ) : (
            <div className="table-responsive">
              <table className="table table-hover align-middle mb-0 small">
                <thead className="table-light">
                  <tr>
                    <th>Customer Name</th>
                    <th>Email Address</th>
                    <th>City / State</th>
                    <th>Phone</th>
                    <th className="text-center">Orders</th>
                    <th className="text-end">Lifetime Spend</th>
                    <th>Last Order Date</th>
                    <th className="text-center">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {customers.map((c) => (
                    <tr key={c.id}>
                      <td>
                        <div className="fw-bold text-dark">{c.first_name} {c.last_name}</div>
                        <div className="text-muted" style={{ fontSize: '0.75rem' }}>
                          Joined: {new Date(c.signup_date).toLocaleDateString()}
                        </div>
                      </td>
                      <td className="text-muted">{c.email}</td>
                      <td>
                        <span className="badge bg-light text-secondary border">{c.city}, {c.state}</span>
                      </td>
                      <td className="text-muted">{c.phone}</td>
                      <td className="text-center">
                        <span className="badge bg-light text-dark border">{c.total_orders}</span>
                      </td>
                      <td className="text-end fw-bold text-dark">
                        ${Number(c.lifetime_spend || 0).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                      </td>
                      <td className="text-muted">
                        {c.last_order_date ? new Date(c.last_order_date).toLocaleDateString() : 'None'}
                      </td>
                      <td className="text-center">
                        <button
                          className="btn btn-sm btn-outline-primary p-1 px-2"
                          onClick={() => handleViewCustomer(c)}
                        >
                          <i className="bi bi-clock-history me-1"></i> Orders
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
              <span className="text-muted small">Showing {customers.length} of {meta.total} records</span>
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

      {/* Customer Orders Modal */}
      {selectedCustomer && (
        <div className="modal fade show d-block" tabIndex="-1" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}>
          <div className="modal-dialog modal-dialog-centered modal-lg">
            <div className="modal-content shadow border-0">
              <div className="modal-header">
                <div>
                  <h5 className="modal-title fw-bold text-dark">
                    {selectedCustomer.first_name} {selectedCustomer.last_name}
                  </h5>
                  <span className="text-muted small">
                    {selectedCustomer.email} · {selectedCustomer.city} · Lifetime Spend: ${Number(selectedCustomer.lifetime_spend || 0).toFixed(2)}
                  </span>
                </div>
                <button
                  type="button"
                  className="btn-close"
                  onClick={() => setSelectedCustomer(null)}
                ></button>
              </div>
              <div className="modal-body p-0 small">
                {loadingOrders ? (
                  <LoadingSpinner text="Loading customer historical orders..." />
                ) : customerOrders.length === 0 ? (
                  <div className="p-4 text-center text-muted">No historical orders found for this customer.</div>
                ) : (
                  <div className="table-responsive">
                    <table className="table table-hover align-middle mb-0">
                      <thead className="table-light">
                        <tr>
                          <th>Order ID</th>
                          <th>Order Date</th>
                          <th>Payment Method</th>
                          <th className="text-center">Status</th>
                          <th className="text-end">Order Total</th>
                        </tr>
                      </thead>
                      <tbody>
                        {customerOrders.map((o) => (
                          <tr key={o.id}>
                            <td className="fw-bold">#{o.id}</td>
                            <td className="text-muted">{new Date(o.order_date).toLocaleDateString()}</td>
                            <td>{o.payment_method}</td>
                            <td className="text-center">
                              <Badge status={o.status} text={o.status} />
                            </td>
                            <td className="text-end fw-semibold text-dark">${Number(o.total_amount).toFixed(2)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
              <div className="modal-footer py-2">
                <button
                  type="button"
                  className="btn btn-sm btn-secondary"
                  onClick={() => setSelectedCustomer(null)}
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
