'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import UploadForm from '@/components/UploadForm';
import { scoreTransactions } from '@/lib/api';
import { Transaction, CarbonScore } from '@/lib/types';

export default function UploadPage() {
  const router = useRouter();
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleUpload = async (transactions: Transaction[]) => {
    setIsProcessing(true);
    setError(null);

    try {
      const score: CarbonScore = await scoreTransactions(transactions);
      
      // Store results in sessionStorage to pass to dashboard
      sessionStorage.setItem('carbonScore', JSON.stringify(score));
      sessionStorage.setItem('transactions', JSON.stringify(transactions));
      
      // Store data quality info if available
      const fixesApplied = transactions.length > 0 ? 
        (sessionStorage.getItem('dataQualityFixes') || '0') : '0';
      sessionStorage.setItem('dataQualityFixes', fixesApplied);
      
      // Redirect to dashboard
      router.push('/dashboard');
    } catch (err: any) {
      setError(err.message || 'Failed to process transactions');
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="min-h-screen bg-background py-12 px-4">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-10">
          <h1 className="text-4xl md:text-5xl font-heading font-bold text-text-primary mb-4">
            Upload Your Transactions
          </h1>
          <p className="text-lg text-text-secondary">
            Upload a CSV file with your transaction data to calculate your carbon footprint
          </p>
        </div>

        <UploadForm onUpload={handleUpload} />

        {isProcessing && (
          <div className="mt-8 text-center">
            <div className="inline-block animate-spin rounded-full h-10 w-10 border-b-2 border-primary mb-4"></div>
            <p className="text-text-secondary">Processing transactions...</p>
            <div className="mt-4 w-full max-w-md mx-auto bg-secondary/20 rounded-full h-2">
              <div className="bg-primary h-2 rounded-full animate-pulse" style={{ width: '60%' }}></div>
            </div>
          </div>
        )}

        {error && (
          <div className="mt-6 card bg-red-50 border border-red-200">
            <p className="text-red-800">{error}</p>
          </div>
        )}

        <div className="mt-10 card bg-secondary/10 border border-secondary/30">
          <h3 className="font-heading font-bold text-text-primary mb-3">CSV Format Requirements</h3>
          <p className="text-sm text-text-secondary mb-3">
            Your CSV file should have the following columns:
          </p>
          <ul className="list-disc list-inside text-sm text-text-secondary space-y-2">
            <li><strong className="text-text-primary">date</strong> - Transaction date (YYYY-MM-DD)</li>
            <li><strong className="text-text-primary">amount</strong> - Transaction amount (numeric)</li>
            <li><strong className="text-text-primary">category</strong> - Category (Food, Transport, Energy, Shopping, Entertainment, Other)</li>
            <li><strong className="text-text-primary">description</strong> - Transaction description</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

