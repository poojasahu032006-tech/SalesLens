import React, { useEffect, useState } from 'react';
import api from '../services/api';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import Badge from '../components/common/Badge';

export default function Orders() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [orders, setOrders] = useState([]);
  const [status, setStatus] = useState('');
  const [page, setPage] = useState(1);
  const [meta, setMeta] = useState({});
  const [selectedOrder, setSelectedOrder] = useState(null);
  const [loadingDetails, setLoadingDetails] = useState(false);

  const fetchOrders = async () => {
    setLoading(true);
    setError(null);
    try {
      const params = {
        page,
        per_page: 10,
      };
      if (status) params.status = status;

      const res = await api.getOrders(params);
      if (res.success) {
        setOrders(res.data || []);
        setMeta(res.meta || {});
      }
    } catch (err) {
      setError(err.message || 'Failed to fetch orders');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
  }, [page, status]);

  const handleViewOrder = async (orderId) => {
    setLoadingDetails(true);
    setSelectedOrder({ id: orderId, items: [] });
    try {
      const res = await api.getOrderById(orderId);
      if (res.success) {
        setSelectedOrder(res.data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoadingDetails(false);
    }
  };

  return (
    <div className="container-fluid px-0">
      <div className="d-flex flex-wrap align-items-center justify-content-between mb-4 gap-2">
        <div>
          <h2 className="fw-bold mb-1 text-dark">Orders & Transactions</h2>
          <p className="text-muted small mb-0">
            Transactional headers, line item unit economics, payment methods, and fulfillment statuses.
          </p>
        </div>
      </div>

      {/* Status Filter Tabs */}
      <div className="card shadow-sm border-0 mb-4 p-2">
        <div className="d-flex flex-wrap gap-1">
          {[
            { label: 'All Orders', value: '' },
            { label: 'Completed', value: 'COMPLETED' },
            { label: 'Pending', value: 'PENDING' },
            { label: 'Cancelled', value: 'CANCELLED' },
            { label: 'Refunded', value: 'REFUNDED' },
          ].map((tab) => (
            <button
              key={tab.value}
              className={`btn btn-sm ${status === tab.value ? 'btn-primary' : 'btn-light text-secondary'}`}
              onClick={() => {
                setStatus(tab.value);
                setPage(1);
              }}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Orders Table */}
      <div className="card shadow-sm border-0 mb-4">
        <div className="card-header bg-white border-0 pt-3 pb-2 d-flex justify-content-between align-items-center">
          <h5 className="fw-bold mb-0 text-dark">Transaction Records</h5>
          <span className="text-muted small">
            Page {meta.page || 1} of {meta.total_pages || 1} ({meta.total || 0} orders)
          </span>
        </div>

        <div className="card-body p-0">
          {loading ? (
            <LoadingSpinner text="Fetching order transactions..." />
          ) : error ? (
            <div className="p-3">
              <ErrorMessage message={error} onRetry={fetchOrders} />
            </div>
          ) : orders.length === 0 ? (
            <div className="text-center text-muted p-5">No orders matched the filter criteria.</div>
          ) : (
            <div className="table-responsive">
              <table className="table table-hover align-middle mb-0 small">
                <thead className="table-light">
                  <tr>
                    <th>Order #</th>
                    <th>Customer Name</th>
                    <th>Date</th>
                    <th>Shipping City</th>
                    <th>Payment Method</th>
                    <th className="text-center">Items</th>
                    <th className="text-center">Status</th>
                    <th className="text-end">Total Amount</th>
                    <th className="text-center">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map((o) => (
                    <tr key={o.id}>
                      <td className="fw-bold text-dark">#{o.id}</td>
                      <td>
                        <div className="fw-semibold text-dark">{o.customer_name}</div>
                        <div className="text-muted" style={{ fontSize: '0.75rem' }}>{o.customer_email}</div>
                      </td>
                      <td className="text-muted">{new Date(o.order_date).toLocaleDateString()}</td>
                      <td>
                        <span className="badge bg-light text-secondary border">{o.shipping_city}</span>
                      </td>
                      <td>{o.payment_method}</td>
                      <td className="text-center">{o.total_units || o.total_items} units</td>
                      <td className="text-center">
                        <Badge status={o.status} text={o.status} />
                      </td>
                      <td className="text-end fw-bold text-dark">
                        ${Number(o.total_amount).toFixed(2)}
                      </td>
                      <td className="text-center">
                        <button
                          className="btn btn-sm btn-outline-primary p-1 px-2"
                          onClick={() => handleViewOrder(o.id)}
                        >
                          <i className="bi bi-receipt me-1"></i> Details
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
              <span className="text-muted small">Showing {orders.length} of {meta.total} orders</span>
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

      {/* Order Itemized Breakdown Modal */}
      {selectedOrder && (
        <div className="modal fade show d-block" tabIndex="-1" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}>
          <div className="modal-dialog modal-dialog-centered modal-lg">
            <div className="modal-content shadow border-0">
              <div className="modal-header">
                <div>
                  <h5 className="modal-title fw-bold text-dark">Order #{selectedOrder.id} Details</h5>
                  <span className="text-muted small">
                    Customer: <strong>{selectedOrder.customer_name}</strong> ({selectedOrder.customer_email})
                  </span>
                </div>
                <button
                  type="button"
                  className="btn-close"
                  onClick={() => setSelectedOrder(null)}
                ></button>
              </div>

              <div className="modal-body p-0 small">
                {loadingDetails ? (
                  <LoadingSpinner text="Loading order line items and profitability..." />
                ) : (
                  <>
                    <div className="p-3 bg-light border-bottom d-flex justify-content-between align-items-center">
                      <div>
                        <span className="text-muted me-3">Date: {new Date(selectedOrder.order_date).toLocaleString()}</span>
                        <span className="text-muted me-3">Payment: {selectedOrder.payment_method}</span>
                        <span className="text-muted">City: {selectedOrder.shipping_city}</span>
                      </div>
                      <Badge status={selectedOrder.status} text={selectedOrder.status} />
                    </div>

                    <div className="table-responsive">
                      <table className="table table-hover align-middle mb-0">
                        <thead className="table-light">
                          <tr>
                            <th>Product / SKU</th>
                            <th className="text-center">Qty</th>
                            <th className="text-end">Unit Price</th>
                            <th className="text-end">Discount</th>
                            <th className="text-end">Line Total</th>
                            <th className="text-end">Line Profit</th>
                          </tr>
                        </thead>
                        <tbody>
                          {(selectedOrder.items || []).map((it) => (
                            <tr key={it.id}>
                              <td>
                                <div className="fw-semibold text-dark">{it.product_name}</div>
                                <div className="text-muted" style={{ fontSize: '0.75rem' }}>{it.sku}</div>
                              </td>
                              <td className="text-center">{it.quantity}</td>
                              <td className="text-end text-muted">${Number(it.unit_price).toFixed(2)}</td>
                              <td className="text-end text-warning">
                                {Number(it.discount_amount) > 0 ? `-$${Number(it.discount_amount).toFixed(2)}` : '$0.00'}
                              </td>
                              <td className="text-end fw-semibold">${Number(it.line_total).toFixed(2)}</td>
                              <td className="text-end text-success fw-semibold">${Number(it.line_profit).toFixed(2)}</td>
                            </tr>
                          ))}
                        </tbody>
                        <tfoot className="table-light">
                          <tr>
                            <td colSpan="4" className="text-end fw-bold">Subtotal:</td>
                            <td colSpan="2" className="text-end">${Number(selectedOrder.subtotal).toFixed(2)}</td>
                          </tr>
                          <tr>
                            <td colSpan="4" className="text-end fw-bold">Discounts:</td>
                            <td colSpan="2" className="text-end text-warning">-${Number(selectedOrder.discount_amount).toFixed(2)}</td>
                          </tr>
                          <tr>
                            <td colSpan="4" className="text-end fw-bold">Tax (GST):</td>
                            <td colSpan="2" className="text-end">${Number(selectedOrder.tax_amount).toFixed(2)}</td>
                          </tr>
                          <tr>
                            <td colSpan="4" className="text-end fw-bold fs-6">Total Amount:</td>
                            <td colSpan="2" className="text-end fw-bold fs-6 text-dark">${Number(selectedOrder.total_amount).toFixed(2)}</td>
                          </tr>
                        </tfoot>
                      </table>
                    </div>
                  </>
                )}
              </div>

              <div className="modal-footer py-2">
                <button
                  type="button"
                  className="btn btn-sm btn-secondary"
                  onClick={() => setSelectedOrder(null)}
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
