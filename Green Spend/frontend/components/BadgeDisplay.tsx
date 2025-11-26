'use client';

import { useState } from 'react';
import { Badge } from '@/lib/types';

interface BadgeDisplayProps {
  badge: Badge;
}

export default function BadgeDisplay({ badge }: BadgeDisplayProps) {
  const [copied, setCopied] = useState(false);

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

  const copyToClipboard = () => {
    const url = `${window.location.origin}${badge.verification_url}`;
    navigator.clipboard.writeText(url);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="card mb-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <h2 className="text-2xl font-heading font-bold text-text-primary mb-6 text-center">
        Your Green Score Badge
      </h2>
      
      <div className="flex flex-col items-center justify-center py-8">
        <div
          className={`w-40 h-40 rounded-full ${getBadgeColor(badge.badge)} flex items-center justify-center mb-6 shadow-button animate-in zoom-in duration-500`}
        >
          <span className="text-7xl font-heading font-bold text-white">{badge.badge}</span>
        </div>
        
        <p className="text-lg text-text-secondary mb-2">
          Badge Grade: <span className="font-heading font-bold text-text-primary">{badge.badge}</span>
        </p>
        <p className="text-sm text-text-secondary mb-8">
          Generated: {new Date(badge.timestamp).toLocaleString()}
        </p>

        <div className="w-full max-w-md mb-6">
          <div className="card bg-secondary/10 border border-secondary/30 mb-4">
            <label className="block text-xs font-medium text-text-secondary mb-1 uppercase tracking-wide">
              Simulated Badge Hash
            </label>
            <p className="font-mono text-xs text-text-primary break-all">{badge.hash}</p>
          </div>

          <label className="block text-sm font-medium text-text-primary mb-2">
            Verification Link
          </label>
          <div className="flex gap-2">
            <input
              type="text"
              readOnly
              value={`${typeof window !== 'undefined' ? window.location.origin : ''}${badge.verification_url}`}
              className="flex-1 px-4 py-2 border border-secondary/30 rounded-button text-sm bg-card text-text-primary"
            />
            <button
              onClick={copyToClipboard}
              className="btn-secondary text-sm"
            >
              {copied ? 'Copied!' : 'Copy'}
            </button>
          </div>
        </div>

        <div className="flex gap-4 mt-4">
          <button
            onClick={() => {
              if (typeof window !== 'undefined') {
                window.location.href = badge.verification_url;
              }
            }}
            className="btn-primary"
          >
            Verify Badge
          </button>
          <button
            onClick={copyToClipboard}
            className="btn-secondary"
          >
            Share
          </button>
        </div>
      </div>
    </div>
  );
}

