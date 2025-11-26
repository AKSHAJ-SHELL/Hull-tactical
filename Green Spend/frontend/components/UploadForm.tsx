'use client';

import { useState } from 'react';
import Papa from 'papaparse';
import { Transaction } from '@/lib/types';
import { cleanTransactions } from '@/lib/api';
import DataQualityCheck from './DataQualityCheck';

export default function UploadForm({ onUpload }: UploadFormProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [showQualityCheck, setShowQualityCheck] = useState(false);
  const [qualityCheckData, setQualityCheckData] = useState<{
    issues: any[];
    originalTransactions: Transaction[];
  } | null>(null);

  const parseCSV = (file: File): Promise<Transaction[]> => {
    return new Promise((resolve, reject) => {
      Papa.parse(file, {
        header: true,
        skipEmptyLines: true,
        complete: (results) => {
          try {
            const transactions: Transaction[] = results.data.map((row: any) => {
              // Validate required fields
              if (!row.date || !row.amount || !row.category || !row.description) {
                throw new Error('CSV must contain columns: date, amount, category, description');
              }

              return {
                date: row.date.trim(),
                amount: parseFloat(row.amount),
                category: row.category.trim(),
                description: row.description.trim(),
              };
            });

            if (transactions.length === 0) {
              throw new Error('No valid transactions found in CSV');
            }

            resolve(transactions);
          } catch (err: any) {
            reject(new Error(err.message || 'Failed to parse CSV'));
          }
        },
        error: (error) => {
          reject(new Error(`CSV parsing error: ${error.message}`));
        },
      });
    });
  };

  const handleFile = async (file: File) => {
    if (!file.name.endsWith('.csv')) {
      setError('Please upload a CSV file');
      return;
    }

    setSelectedFile(file);
    setIsLoading(true);
    setError(null);
    setUploadProgress(0);

    // Simulate progress
    const progressInterval = setInterval(() => {
      setUploadProgress((prev) => {
        if (prev >= 90) {
          clearInterval(progressInterval);
          return 90;
        }
        return prev + 10;
      });
    }, 100);

    try {
      const transactions = await parseCSV(file);
      setUploadProgress(90);
      
      // Clean transactions using Smart Categorizer
      try {
        const cleanResult = await cleanTransactions(transactions);
        
        if (cleanResult.issues.length > 0) {
          // Show quality check modal
          setQualityCheckData({
            issues: cleanResult.issues,
            originalTransactions: transactions,
          });
          setShowQualityCheck(true);
          setUploadProgress(100);
          clearInterval(progressInterval);
        } else {
          // No issues, proceed directly
          setUploadProgress(100);
          setTimeout(() => {
            onUpload(cleanResult.cleaned_transactions);
            setSelectedFile(null);
            setUploadProgress(0);
          }, 300);
        }
      } catch (cleanError: any) {
        // If cleaning fails, proceed with original transactions
        console.warn('Cleaning failed, using original transactions:', cleanError);
        setUploadProgress(100);
        setTimeout(() => {
          onUpload(transactions);
          setSelectedFile(null);
          setUploadProgress(0);
        }, 300);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to process file');
      clearInterval(progressInterval);
      setUploadProgress(0);
      setSelectedFile(null);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    const file = e.dataTransfer.files[0];
    if (file) {
      handleFile(file);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      handleFile(file);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div
        className={`border-2 border-dashed rounded-card p-10 text-center transition-all duration-200 ${
          isDragging
            ? 'border-primary bg-primary/5'
            : selectedFile
            ? 'border-secondary bg-secondary/5'
            : 'border-text-secondary/30 hover:border-primary/50 bg-card'
        }`}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
      >
        <input
          type="file"
          accept=".csv"
          onChange={handleFileInput}
          className="hidden"
          id="csv-upload"
          disabled={isLoading}
        />
        <label
          htmlFor="csv-upload"
          className="cursor-pointer flex flex-col items-center"
        >
          <div className="mb-6">
            <svg
              className="w-16 h-16 text-primary mx-auto"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
              />
            </svg>
          </div>
          
          {selectedFile && !isLoading ? (
            <div className="w-full">
              <p className="text-lg font-medium text-text-primary mb-2">
                ✓ {selectedFile.name}
              </p>
              <p className="text-sm text-text-secondary mb-4">
                {formatFileSize(selectedFile.size)}
              </p>
            </div>
          ) : (
            <>
              <p className="text-lg font-medium text-text-primary mb-2">
                {isLoading ? 'Processing...' : 'Upload CSV File'}
              </p>
              <p className="text-sm text-text-secondary mb-4">
                Drag and drop your transactions CSV or click to browse
              </p>
            </>
          )}

          {isLoading && (
            <div className="w-full max-w-md mx-auto mt-4">
              <div className="bg-secondary/20 rounded-full h-2 mb-2">
                <div 
                  className="bg-primary h-2 rounded-full transition-all duration-300"
                  style={{ width: `${uploadProgress}%` }}
                ></div>
              </div>
              <p className="text-xs text-text-secondary">{uploadProgress}%</p>
            </div>
          )}

          {!selectedFile && !isLoading && (
            <button
              type="button"
              className="btn-primary mt-4"
              onClick={(e) => {
                e.preventDefault();
                document.getElementById('csv-upload')?.click();
              }}
            >
              Browse Files
            </button>
          )}
        </label>
      </div>

      {selectedFile && !isLoading && (
        <div className="mt-6 text-center">
          <button
            onClick={() => {
              if (selectedFile) {
                handleFile(selectedFile);
              }
            }}
            className="btn-primary text-lg px-10 py-4"
          >
            Analyze My Carbon Footprint
          </button>
        </div>
      )}

      {error && (
        <div className="mt-4 card bg-red-50 border border-red-200">
          <p className="text-red-800 text-sm">{error}</p>
        </div>
      )}

      <p className="mt-6 text-center text-xs text-text-secondary">
        Required columns: date, amount, category, description
      </p>

      {showQualityCheck && qualityCheckData && (
        <DataQualityCheck
          issues={qualityCheckData.issues}
          originalTransactions={qualityCheckData.originalTransactions}
          onApply={(cleanedTransactions) => {
            setShowQualityCheck(false);
            setQualityCheckData(null);
            onUpload(cleanedTransactions);
            setSelectedFile(null);
            setUploadProgress(0);
          }}
          onSkip={() => {
            setShowQualityCheck(false);
            setQualityCheckData(null);
            onUpload(qualityCheckData.originalTransactions);
            setSelectedFile(null);
            setUploadProgress(0);
          }}
        />
      )}
    </div>
  );
}

