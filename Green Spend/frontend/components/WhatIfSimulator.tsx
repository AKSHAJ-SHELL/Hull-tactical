'use client';

import { useState, useEffect, useCallback } from 'react';
import { CategoryBreakdown, Adjustment, SimulateResponse } from '@/lib/types';
import { simulateFootprint, optimizeForBadge } from '@/lib/api';

interface WhatIfSimulatorProps {
  categoryBreakdown: CategoryBreakdown[];
  currentBadge: string;
  currentFootprint: number;
}

export default function WhatIfSimulator({
  categoryBreakdown,
  currentBadge,
  currentFootprint,
}: WhatIfSimulatorProps) {
  const [adjustments, setAdjustments] = useState<Map<string, number>>(new Map());
  const [projection, setProjection] = useState<SimulateResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isOptimizing, setIsOptimizing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Initialize adjustments map
  useEffect(() => {
    const initialMap = new Map<string, number>();
    categoryBreakdown.forEach((cat) => {
      initialMap.set(cat.category, 0);
    });
    setAdjustments(initialMap);
  }, [categoryBreakdown]);

  // Debounced simulation
  const simulate = useCallback(
    async (adjustmentsMap: Map<string, number>) => {
      const adjustmentList: Adjustment[] = Array.from(adjustmentsMap.entries())
        .filter(([_, value]) => value > 0)
        .map(([category, reduction_percent]) => ({
          category,
          reduction_percent,
        }));

      if (adjustmentList.length === 0) {
        setProjection(null);
        return;
      }

      setIsLoading(true);
      setError(null);

      try {
        const result = await simulateFootprint(categoryBreakdown, adjustmentList);
        setProjection(result);
      } catch (err: any) {
        setError(err.message || 'Failed to simulate');
        setProjection(null);
      } finally {
        setIsLoading(false);
      }
    },
    [categoryBreakdown]
  );

  // Debounce simulation calls
  useEffect(() => {
    const timer = setTimeout(() => {
      simulate(adjustments);
    }, 300);

    return () => clearTimeout(timer);
  }, [adjustments, simulate]);

  const handleSliderChange = (category: string, value: number) => {
    const newAdjustments = new Map(adjustments);
    newAdjustments.set(category, value);
    setAdjustments(newAdjustments);
  };

  const handleOptimize = async () => {
    setIsOptimizing(true);
    setError(null);

    try {
      const result = await optimizeForBadge(categoryBreakdown, 'A', 30.0);
      
      // Apply suggested adjustments
      const newAdjustments = new Map<string, number>();
      categoryBreakdown.forEach((cat) => {
        const suggested = result.suggested_adjustments.find(
          (adj) => adj.category === cat.category
        );
        newAdjustments.set(cat.category, suggested?.reduction_percent || 0);
      });
      setAdjustments(newAdjustments);
      
      // Set projection from optimize result
      setProjection({
        projected_footprint: result.projected_footprint,
        projected_amount: 0, // Will be recalculated
        projected_breakdown: result.projected_breakdown,
        projected_badge: result.projected_badge,
      });
    } catch (err: any) {
      setError(err.message || 'Failed to optimize');
    } finally {
      setIsOptimizing(false);
    }
  };

  const resetSliders = () => {
    const resetMap = new Map<string, number>();
    categoryBreakdown.forEach((cat) => {
      resetMap.set(cat.category, 0);
    });
    setAdjustments(resetMap);
    setProjection(null);
  };

  const getBadgeColor = (badge: string) => {
    switch (badge) {
      case 'A':
        return 'text-success';
      case 'B':
        return 'text-secondary';
      case 'C':
        return 'text-warning';
      default:
        return 'text-text-secondary';
    }
  };

  const getImpactLevel = (category: string, reduction: number) => {
    const cat = categoryBreakdown.find((c) => c.category === category);
    if (!cat) return 'low';
    
    const impact = (cat.footprint * reduction) / 100;
    if (impact > 20) return 'high';
    if (impact > 10) return 'medium';
    return 'low';
  };

  return (
    <div className="card mb-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-heading font-bold text-text-primary mb-2">
            What-If Simulator
          </h2>
          <p className="text-text-secondary">
            Explore how reducing spending in different categories affects your carbon footprint
          </p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={handleOptimize}
            disabled={isOptimizing}
            className="btn-primary text-sm disabled:opacity-50"
          >
            {isOptimizing ? 'Optimizing...' : 'Auto-Optimize for Badge A'}
          </button>
          <button
            onClick={resetSliders}
            className="btn-secondary text-sm"
          >
            Reset
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-card">
          <p className="text-red-800 text-sm">{error}</p>
        </div>
      )}

      <div className="space-y-6 mb-6">
        {categoryBreakdown.map((cat) => {
          const reduction = adjustments.get(cat.category) || 0;
          const impact = getImpactLevel(cat.category, reduction);
          
          return (
            <div key={cat.category} className="space-y-2">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className="font-medium text-text-primary w-24">{cat.category}</span>
                  <span className="text-sm text-text-secondary">
                    Current: {cat.footprint.toFixed(2)} kg CO₂
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-medium text-primary w-16 text-right">
                    -{reduction}%
                  </span>
                  {impact === 'high' && (
                    <span className="text-xs px-2 py-1 bg-success/20 text-success rounded">
                      High Impact
                    </span>
                  )}
                </div>
              </div>
              <input
                type="range"
                min="0"
                max="50"
                step="5"
                value={reduction}
                onChange={(e) => handleSliderChange(cat.category, parseInt(e.target.value))}
                className="w-full h-2 bg-secondary/20 rounded-lg appearance-none cursor-pointer accent-primary"
              />
              <div className="flex justify-between text-xs text-text-secondary">
                <span>0%</span>
                <span>25%</span>
                <span>50%</span>
              </div>
            </div>
          );
        })}
      </div>

      {isLoading && (
        <div className="text-center py-4">
          <div className="inline-block animate-spin rounded-full h-6 w-6 border-b-2 border-primary"></div>
          <p className="text-sm text-text-secondary mt-2">Calculating projection...</p>
        </div>
      )}

      {projection && !isLoading && (
        <div className="border-t border-secondary/20 pt-6">
          <h3 className="font-heading font-bold text-text-primary mb-4">Projection Results</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-secondary/10 rounded-card p-4">
              <p className="text-sm text-text-secondary mb-1">Projected Footprint</p>
              <p className="text-2xl font-heading font-bold text-text-primary">
                {projection.projected_footprint.toFixed(2)} <span className="text-sm">kg CO₂</span>
              </p>
              <p className="text-xs text-text-secondary mt-1">
                {projection.projected_footprint < currentFootprint ? (
                  <span className="text-success">
                    ↓ {(currentFootprint - projection.projected_footprint).toFixed(2)} kg saved
                  </span>
                ) : (
                  <span className="text-warning">
                    ↑ {(projection.projected_footprint - currentFootprint).toFixed(2)} kg increase
                  </span>
                )}
              </p>
            </div>
            
            <div className="bg-secondary/10 rounded-card p-4">
              <p className="text-sm text-text-secondary mb-1">Projected Badge</p>
              <div className="flex items-center gap-2">
                <span className={`text-3xl font-heading font-bold ${getBadgeColor(projection.projected_badge)}`}>
                  {projection.projected_badge}
                </span>
                {projection.projected_badge !== currentBadge && (
                  <span className="text-xs text-success">
                    {projection.projected_badge < currentBadge ? '↑ Improved' : '↓ Changed'}
                  </span>
                )}
              </div>
            </div>
            
            <div className="bg-secondary/10 rounded-card p-4">
              <p className="text-sm text-text-secondary mb-1">Current Badge</p>
              <span className={`text-3xl font-heading font-bold ${getBadgeColor(currentBadge)}`}>
                {currentBadge}
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

