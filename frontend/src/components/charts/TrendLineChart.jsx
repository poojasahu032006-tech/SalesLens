import React from 'react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';

export default function TrendLineChart({ data, height = 300, showProfit = true }) {
  if (!data || data.length === 0) {
    return <div className="text-center text-muted p-4">No trend data available</div>;
  }

  const formatCurrency = (val) => `$${Number(val).toLocaleString()}`;

  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <AreaChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="colorRevenue" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#0d6efd" stopOpacity={0.25} />
              <stop offset="95%" stopColor="#0d6efd" stopOpacity={0.0} />
            </linearGradient>
            <linearGradient id="colorProfit" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#198754" stopOpacity={0.25} />
              <stop offset="95%" stopColor="#198754" stopOpacity={0.0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e9ecef" />
          <XAxis
            dataKey="date"
            tick={{ fontSize: 12, fill: '#6c757d' }}
            stroke="#dee2e6"
          />
          <YAxis
            tickFormatter={formatCurrency}
            tick={{ fontSize: 12, fill: '#6c757d' }}
            stroke="#dee2e6"
          />
          <Tooltip
            formatter={(value, name) => [formatCurrency(value), name === 'revenue' ? 'Gross Revenue' : 'Profit']}
            labelFormatter={(label) => `Date: ${label}`}
            contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #dee2e6', boxShadow: '0 2px 8px rgba(0,0,0,0.08)' }}
          />
          <Legend verticalAlign="top" height={36} iconType="circle" />
          <Area
            type="monotone"
            dataKey="revenue"
            name="Gross Revenue"
            stroke="#0d6efd"
            strokeWidth={2}
            fillOpacity={1}
            fill="url(#colorRevenue)"
          />
          {showProfit && (
            <Area
              type="monotone"
              dataKey="profit"
              name="Net Profit"
              stroke="#198754"
              strokeWidth={2}
              fillOpacity={1}
              fill="url(#colorProfit)"
            />
          )}
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
