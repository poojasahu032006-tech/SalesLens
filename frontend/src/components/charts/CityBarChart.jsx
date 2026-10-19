import React from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts';

export default function CityBarChart({ data, height = 300 }) {
  if (!data || data.length === 0) {
    return <div className="text-center text-muted p-4">No city sales data available</div>;
  }

  const formatCurrency = (val) => `$${Number(val).toLocaleString()}`;

  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <BarChart data={data} layout="vertical" margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e9ecef" />
          <XAxis type="number" tickFormatter={formatCurrency} tick={{ fontSize: 12, fill: '#6c757d' }} />
          <YAxis type="category" dataKey="city" tick={{ fontSize: 12, fill: '#495057' }} width={85} />
          <Tooltip
            formatter={(value) => [formatCurrency(value), 'Revenue']}
            contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #dee2e6' }}
          />
          <Bar dataKey="total_revenue" name="Total Revenue" fill="#0d6efd" radius={[0, 4, 4, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
