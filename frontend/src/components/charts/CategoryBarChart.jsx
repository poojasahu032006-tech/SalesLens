import React from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';

export default function CategoryBarChart({ data, height = 300 }) {
  if (!data || data.length === 0) {
    return <div className="text-center text-muted p-4">No category data available</div>;
  }

  const formatCurrency = (val) => `$${Number(val).toLocaleString()}`;

  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <BarChart data={data} margin={{ top: 10, right: 20, left: 10, bottom: 20 }}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e9ecef" />
          <XAxis
            dataKey="category_name"
            tick={{ fontSize: 11, fill: '#6c757d' }}
            interval={0}
            angle={-15}
            textAnchor="end"
          />
          <YAxis tickFormatter={formatCurrency} tick={{ fontSize: 12, fill: '#6c757d' }} />
          <Tooltip
            formatter={(value, name) => [
              name.includes('Profit') ? formatCurrency(value) : formatCurrency(value),
              name,
            ]}
            contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #dee2e6' }}
          />
          <Legend verticalAlign="top" height={36} iconType="circle" />
          <Bar dataKey="revenue" name="Revenue" fill="#0d6efd" radius={[4, 4, 0, 0]} />
          <Bar dataKey="profit" name="Profit" fill="#198754" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
