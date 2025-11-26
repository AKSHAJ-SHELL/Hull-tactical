'use client';

import { CategoryBreakdown } from '@/lib/types';

interface ResultsCardProps {
  totalFootprint: number;
  totalAmount: number;
  categoryBreakdown: CategoryBreakdown[];
}

export default function ResultsCard({
  totalFootprint,
  totalAmount,
  categoryBreakdown,
}: ResultsCardProps) {
  // Determine badge color based on footprint
  const getBadgeGradient = (footprint: number) => {
    if (footprint < 500) return 'from-primary to-primary/80';
    if (footprint < 1500) return 'from-secondary to-secondary/80';
    return 'from-warning to-warning/80';
  };

  return (
    <div className="card mb-6">
      <h2 className="text-2xl font-heading font-bold text-text-primary mb-6">Carbon Footprint Summary</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
        <div className={`bg-gradient-to-br ${getBadgeGradient(totalFootprint)} rounded-card p-6 text-white`}>
          <p className="text-sm opacity-90 mb-2">Total Carbon Footprint</p>
          <p className="text-4xl font-heading font-bold">
            {totalFootprint.toFixed(2)} <span className="text-xl">kg CO₂</span>
          </p>
        </div>
        
        <div className="bg-secondary/20 rounded-card p-6">
          <p className="text-sm text-text-secondary mb-2">Total Amount Spent</p>
          <p className="text-4xl font-heading font-bold text-text-primary">
            ${totalAmount.toFixed(2)}
          </p>
        </div>
      </div>

      <div className="mt-6">
        <h3 className="text-lg font-heading font-bold text-text-primary mb-4">Category Breakdown</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b-2 border-secondary/30">
                <th className="text-left py-3 px-4 font-heading font-bold text-text-primary">Category</th>
                <th className="text-right py-3 px-4 font-heading font-bold text-text-primary">Amount</th>
                <th className="text-right py-3 px-4 font-heading font-bold text-text-primary">Footprint</th>
                <th className="text-right py-3 px-4 font-heading font-bold text-text-primary">Percentage</th>
              </tr>
            </thead>
            <tbody>
              {categoryBreakdown.map((category, index) => (
                <tr
                  key={index}
                  className="border-b border-secondary/10 hover:bg-secondary/5 transition-colors"
                >
                  <td className="py-3 px-4 font-medium text-text-primary">{category.category}</td>
                  <td className="py-3 px-4 text-right text-text-secondary">${category.amount.toFixed(2)}</td>
                  <td className="py-3 px-4 text-right text-primary font-semibold">
                    {category.footprint.toFixed(2)} kg
                  </td>
                  <td className="py-3 px-4 text-right text-text-secondary">{category.percentage.toFixed(1)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

