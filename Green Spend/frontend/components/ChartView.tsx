'use client';

import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { CategoryBreakdown } from '@/lib/types';

interface ChartViewProps {
  categoryBreakdown: CategoryBreakdown[];
}

// Using the approved color palette: Primary Green, Light Green, Orange for warnings
const COLORS = ['#4CAF50', '#A5D6A7', '#FF9800', '#4CAF50', '#A5D6A7', '#FF9800'];

export default function ChartView({ categoryBreakdown }: ChartViewProps) {
  // Prepare data for charts
  const pieData = categoryBreakdown.map((cat) => ({
    name: cat.category,
    value: cat.footprint,
    percentage: cat.percentage,
  }));

  const barData = categoryBreakdown.map((cat) => ({
    category: cat.category,
    footprint: cat.footprint,
    amount: cat.amount,
    percentage: cat.percentage,
  }));

  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      const value = payload[0].value;
      return (
        <div className="bg-card border border-secondary/20 rounded-card p-3 shadow-card">
          <p className="font-heading font-bold text-text-primary mb-2">{data.name || data.category}</p>
          <p className="text-sm text-primary font-semibold mb-1">
            {value.toFixed(2)} kg CO₂
          </p>
          {data.percentage !== undefined && (
            <p className="text-xs text-text-secondary">
              {data.percentage.toFixed(1)}% of total
            </p>
          )}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
      {/* Pie Chart */}
      <div className="card">
        <h3 className="text-lg font-heading font-bold text-text-primary mb-4">Footprint by Category</h3>
        <ResponsiveContainer width="100%" height={300}>
          <PieChart>
            <Pie
              data={pieData}
              cx="50%"
              cy="50%"
              labelLine={false}
              label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
              outerRadius={90}
              fill="#4CAF50"
              dataKey="value"
            >
              {pieData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
          </PieChart>
        </ResponsiveContainer>
      </div>

      {/* Bar Chart */}
      <div className="card">
        <h3 className="text-lg font-heading font-bold text-text-primary mb-4">Category Comparison</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={barData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#A5D6A7" opacity={0.3} />
            <XAxis 
              dataKey="category" 
              angle={-45} 
              textAnchor="end" 
              height={80}
              tick={{ fill: '#757575', fontSize: 12 }}
            />
            <YAxis tick={{ fill: '#757575', fontSize: 12 }} />
            <Tooltip content={<CustomTooltip />} />
            <Legend />
            <Bar dataKey="footprint" fill="#4CAF50" name="Carbon Footprint (kg CO₂)" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

