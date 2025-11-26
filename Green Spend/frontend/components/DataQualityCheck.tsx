'use client';

import { useState } from 'react';
import { Transaction, CategorizationIssue } from '@/lib/types';

interface DataQualityCheckProps {
  issues: CategorizationIssue[];
  originalTransactions: Transaction[];
  onApply: (transactions: Transaction[]) => void;
  onSkip: () => void;
}

export default function DataQualityCheck({
  issues,
  originalTransactions,
  onApply,
  onSkip,
}: DataQualityCheckProps) {
  const [selectedFixes, setSelectedFixes] = useState<Set<number>>(
    new Set(issues.map((issue) => issue.transaction_index))
  );

  const toggleFix = (index: number) => {
    const newSet = new Set(selectedFixes);
    if (newSet.has(index)) {
      newSet.delete(index);
    } else {
      newSet.add(index);
    }
    setSelectedFixes(newSet);
  };

  const applyAll = () => {
    setSelectedFixes(new Set(issues.map((issue) => issue.transaction_index)));
  };

  const applySelected = () => {
    const cleaned = originalTransactions.map((transaction, idx) => {
      const issue = issues.find((i) => i.transaction_index === idx);
      if (issue && selectedFixes.has(idx)) {
        return {
          ...transaction,
          category: issue.suggested_category,
        };
      }
      return transaction;
    });
    onApply(cleaned);
  };

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-success';
    if (confidence >= 0.6) return 'text-primary';
    return 'text-warning';
  };

  const getConfidenceLabel = (confidence: number) => {
    if (confidence >= 0.8) return 'High';
    if (confidence >= 0.6) return 'Medium';
    return 'Low';
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="card max-w-3xl w-full max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-2xl font-heading font-bold text-text-primary mb-2">
              Data Quality Check
            </h2>
            <p className="text-text-secondary">
              We found {issues.length} transaction{issues.length !== 1 ? 's' : ''} with categorization issues
            </p>
          </div>
          <button
            onClick={onSkip}
            className="text-text-secondary hover:text-text-primary transition-colors"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div className="mb-6">
          <div className="flex gap-4 mb-4">
            <button
              onClick={applyAll}
              className="btn-secondary text-sm"
            >
              Select All
            </button>
            <button
              onClick={() => setSelectedFixes(new Set())}
              className="btn-secondary text-sm"
            >
              Deselect All
            </button>
          </div>

          <div className="space-y-3 max-h-96 overflow-y-auto">
            {issues.map((issue, idx) => {
              const transaction = originalTransactions[issue.transaction_index];
              const isSelected = selectedFixes.has(issue.transaction_index);

              return (
                <div
                  key={idx}
                  className={`border rounded-card p-4 transition-colors ${
                    isSelected
                      ? 'border-primary bg-primary/5'
                      : 'border-secondary/30 bg-card'
                  }`}
                >
                  <div className="flex items-start gap-4">
                    <input
                      type="checkbox"
                      checked={isSelected}
                      onChange={() => toggleFix(issue.transaction_index)}
                      className="mt-1 w-5 h-5 text-primary rounded focus:ring-primary"
                    />
                    <div className="flex-1">
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex-1">
                          <p className="text-sm font-medium text-text-primary mb-1">
                            {transaction.description}
                          </p>
                          <p className="text-xs text-text-secondary">
                            ${transaction.amount.toFixed(2)} • {transaction.date}
                          </p>
                        </div>
                        <div className="text-right ml-4">
                          <span
                            className={`text-xs font-semibold ${getConfidenceColor(issue.confidence)}`}
                          >
                            {getConfidenceLabel(issue.confidence)} ({Math.round(issue.confidence * 100)}%)
                          </span>
                        </div>
                      </div>

                      <div className="flex items-center gap-3 mt-3">
                        <div className="flex items-center gap-2">
                          <span className="text-xs text-text-secondary">Current:</span>
                          <span className="px-2 py-1 bg-red-50 text-red-700 rounded text-xs font-medium">
                            {issue.original_category}
                          </span>
                        </div>
                        <svg className="w-4 h-4 text-text-secondary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                        </svg>
                        <div className="flex items-center gap-2">
                          <span className="text-xs text-text-secondary">Suggested:</span>
                          <span className="px-2 py-1 bg-success/20 text-success rounded text-xs font-medium">
                            {issue.suggested_category}
                          </span>
                        </div>
                      </div>

                      <p className="text-xs text-text-secondary mt-2 italic">
                        {issue.reason}
                      </p>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="flex gap-4 pt-4 border-t border-secondary/20">
          <button
            onClick={onSkip}
            className="btn-secondary flex-1"
          >
            Continue Anyway
          </button>
          <button
            onClick={applySelected}
            disabled={selectedFixes.size === 0}
            className="btn-primary flex-1 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Apply {selectedFixes.size} Fix{selectedFixes.size !== 1 ? 'es' : ''}
          </button>
        </div>
      </div>
    </div>
  );
}

