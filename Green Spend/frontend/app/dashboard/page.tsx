'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import ResultsCard from '@/components/ResultsCard';
import ChartView from '@/components/ChartView';
import BadgeDisplay from '@/components/BadgeDisplay';
import WhatIfSimulator from '@/components/WhatIfSimulator';
import GreenCoach from '@/components/GreenCoach';
import { generateBadge } from '@/lib/api';
import { CarbonScore, Badge } from '@/lib/types';

export default function DashboardPage() {
  const router = useRouter();
  const [score, setScore] = useState<CarbonScore | null>(null);
  const [badge, setBadge] = useState<Badge | null>(null);
  const [isGeneratingBadge, setIsGeneratingBadge] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Load score from sessionStorage
    const scoreData = sessionStorage.getItem('carbonScore');
    if (!scoreData) {
      router.push('/upload');
      return;
    }

    try {
      const parsedScore: CarbonScore = JSON.parse(scoreData);
      setScore(parsedScore);
    } catch (err) {
      router.push('/upload');
    }
  }, [router]);

  const handleGenerateBadge = async () => {
    if (!score) return;

    setIsGeneratingBadge(true);
    setError(null);

    try {
      const newBadge = await generateBadge(
        score.total_footprint,
        score.category_breakdown
      );
      setBadge(newBadge);
    } catch (err: any) {
      setError(err.message || 'Failed to generate badge');
    } finally {
      setIsGeneratingBadge(false);
    }
  };

  if (!score) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-text-secondary">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  const calculateCurrentBadge = (footprint: number): string => {
    if (footprint < 500) return 'A';
    if (footprint < 1500) return 'B';
    return 'C';
  };

  const getRecommendationIcon = (category: string) => {
    switch (category.toLowerCase()) {
      case 'energy':
        return '⚡';
      case 'transport':
        return '🚗';
      case 'shopping':
        return '🛍️';
      case 'food':
        return '🌱';
      case 'entertainment':
        return '🎬';
      default:
        return '💡';
    }
  };

  return (
    <div className="min-h-screen bg-background py-12 px-4">
      <div className="max-w-6xl mx-auto">
        <div className="text-center mb-10">
          <h1 className="text-4xl md:text-5xl font-heading font-bold text-text-primary mb-4">
            Your Carbon Footprint Dashboard
          </h1>
          <p className="text-lg text-text-secondary">Your detailed carbon footprint analysis</p>
        </div>

        {badge && <BadgeDisplay badge={badge} />}

        <ResultsCard
          totalFootprint={score.total_footprint}
          totalAmount={score.total_amount}
          categoryBreakdown={score.category_breakdown}
        />

        <ChartView categoryBreakdown={score.category_breakdown} />

        <WhatIfSimulator
          categoryBreakdown={score.category_breakdown}
          currentBadge={badge?.badge || calculateCurrentBadge(score.total_footprint)}
          currentFootprint={score.total_footprint}
        />

        <GreenCoach
          totalFootprint={score.total_footprint}
          categoryBreakdown={score.category_breakdown}
        />

        <div className="card mb-6">
          <h2 className="text-2xl font-heading font-bold text-text-primary mb-6">Recommendations</h2>
          <div className="space-y-5">
            {score.recommendations.map((rec, index) => (
              <div key={index} className="border-l-4 border-primary pl-5 py-3 hover:bg-secondary/5 transition-colors rounded-r-card">
                <div className="flex items-start gap-3">
                  <span className="text-2xl">{getRecommendationIcon(rec.category)}</span>
                  <div className="flex-1">
                    <h3 className="font-heading font-bold text-text-primary mb-2">{rec.category}</h3>
                    <p className="text-text-secondary mb-2 leading-relaxed">{rec.suggestion}</p>
                    <p className="text-primary text-sm font-semibold">
                      Potential savings: {rec.potential_savings.toFixed(2)} kg CO₂
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {!badge && (
          <div className="text-center mb-8">
            <button
              onClick={handleGenerateBadge}
              disabled={isGeneratingBadge}
              className="btn-primary text-lg px-10 py-4 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isGeneratingBadge ? (
                <span className="flex items-center gap-2">
                  <span className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></span>
                  Generating Badge...
                </span>
              ) : (
                'Generate Green Score Badge'
              )}
            </button>
          </div>
        )}

        {error && (
          <div className="mt-6 card bg-red-50 border border-red-200">
            <p className="text-red-800">{error}</p>
          </div>
        )}

        <div className="text-center mt-10">
          <button
            onClick={() => router.push('/upload')}
            className="text-primary hover:text-primary-dark font-medium transition-colors"
          >
            Upload New Transactions
          </button>
        </div>
      </div>
    </div>
  );
}

