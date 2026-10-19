import React from 'react';
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
} from 'recharts';

export default function SegmentPieChart({ data, height = 300, dataKey = 'customer_count' }) {
  if (!data || data.length === 0) {
    return <div className="text-center text-muted p-4">No segment data available</div>;
  }

  const COLORS = ['#10B981', '#3B82F6', '#EF4444', '#F59E0B', '#6B7280'];

  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <PieChart>
          <Pie
            data={data}
            dataKey={dataKey}
            nameKey="segment"
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={95}
            paddingAngle={3}
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color || COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip
            formatter={(val, name, item) => {
              if (dataKey === 'total_revenue') {
                return [`$${Number(val).toLocaleString()}`, 'Revenue'];
              }
              return [`${val} customers (${item.payload.customer_percentage}%)`, 'Customer Base'];
            }}
            contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #dee2e6' }}
          />
          <Legend
            verticalAlign="bottom"
            height={36}
            iconType="circle"
            formatter={(value) => <span className="small text-secondary">{value}</span>}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
