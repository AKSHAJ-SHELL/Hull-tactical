'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { verifyBadge } from '@/lib/api';
import { VerificationData } from '@/lib/types';

export default function VerifyPage() {
  const params = useParams();
  const router = useRouter();
  const hash = params.hash as string;
  
  const [verification, setVerification] = useState<VerificationData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchVerification = async () => {
      if (!hash) {
        setError('Invalid verification hash');
        setIsLoading(false);
        return;
      }

      try {
        const data = await verifyBadge(hash);
        setVerification(data);
      } catch (err: any) {
        setError(err.message || 'Failed to verify badge');
      } finally {
        setIsLoading(false);
      }
    };

    fetchVerification();
  }, [hash]);

  const getBadgeColor = (badgeGrade: string) => {
    switch (badgeGrade) {
      case 'A':
        return 'bg-primary';
      case 'B':
        return 'bg-secondary';
      case 'C':
        return 'bg-warning';
      default:
        return 'bg-text-secondary';
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-text-secondary">Verifying badge...</p>
        </div>
      </div>
    );
  }

  if (error || !verification) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="text-center max-w-md mx-auto px-4">
          <div className="card bg-red-50 border border-red-200">
            <div className="text-5xl mb-4">🔒</div>
            <h2 className="text-2xl font-heading font-bold text-red-800 mb-2">Verification Failed</h2>
            <p className="text-red-600 mb-6">{error || 'Badge not found'}</p>
            <button
              onClick={() => router.push('/')}
              className="btn-primary bg-red-500 hover:bg-red-600"
            >
              Go Home
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background py-12 px-4">
      <div className="max-w-2xl mx-auto">
        <div className="card">
          <div className="text-center mb-8">
            <div className="flex items-center justify-center mb-6">
              <div
                className={`w-32 h-32 rounded-full ${getBadgeColor(verification.badge)} flex items-center justify-center shadow-button animate-in zoom-in duration-500`}
              >
                <span className="text-6xl font-heading font-bold text-white">{verification.badge}</span>
              </div>
            </div>
            
            {verification.verified && (
              <div className="inline-flex items-center gap-2 px-5 py-2 bg-success/20 text-success rounded-full mb-4 border border-success/30">
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                </svg>
                <span className="font-heading font-bold">Verified ✅</span>
              </div>
            )}

            <h1 className="text-3xl md:text-4xl font-heading font-bold text-text-primary mb-3">
              Badge Verification
            </h1>
            <p className="text-text-secondary">Badge Grade: {verification.badge}</p>
          </div>

          <div className="space-y-6 mb-8">
            <div className="border-t border-secondary/20 pt-6">
              <h3 className="font-heading font-bold text-text-primary mb-4">Verification Details</h3>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between items-start">
                  <span className="text-text-secondary font-medium">Hash:</span>
                  <span className="font-mono text-text-primary text-xs break-all text-right max-w-[70%]">{verification.hash}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-text-secondary font-medium">Timestamp:</span>
                  <span className="text-text-primary">
                    {new Date(verification.timestamp).toLocaleString()}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-text-secondary font-medium">Carbon Footprint:</span>
                  <span className="text-primary font-heading font-bold">
                    {verification.footprint.toFixed(2)} kg CO₂
                  </span>
                </div>
              </div>
            </div>

            {verification.data.category_breakdown && (
              <div className="border-t border-secondary/20 pt-6">
                <h3 className="font-heading font-bold text-text-primary mb-4">Category Breakdown</h3>
                <div className="space-y-3">
                  {verification.data.category_breakdown.map((cat: any, index: number) => (
                    <div key={index} className="flex justify-between text-sm py-2 border-b border-secondary/10 last:border-0">
                      <span className="text-text-secondary font-medium">{cat.category}:</span>
                      <span className="text-text-primary">
                        {cat.footprint.toFixed(2)} kg CO₂ <span className="text-text-secondary">({cat.percentage.toFixed(1)}%)</span>
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="border-t border-secondary/20 pt-6">
            <button
              onClick={() => router.push('/')}
              className="w-full btn-primary"
            >
              Return to Home
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

