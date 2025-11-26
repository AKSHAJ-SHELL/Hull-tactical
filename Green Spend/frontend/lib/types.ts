/**
 * TypeScript interfaces matching backend Pydantic models
 */

export interface Transaction {
  date: string;
  amount: number;
  category: string;
  description: string;
}

export interface CategoryBreakdown {
  category: string;
  amount: number;
  footprint: number;
  percentage: number;
}

export interface Recommendation {
  category: string;
  suggestion: string;
  potential_savings: number;
}

export interface CarbonScore {
  total_footprint: number;
  total_amount: number;
  category_breakdown: CategoryBreakdown[];
  recommendations: Recommendation[];
}

export interface Badge {
  hash: string;
  badge: string;
  timestamp: string;
  verification_url: string;
}

export interface VerificationData {
  hash: string;
  badge: string;
  timestamp: string;
  footprint: number;
  data: {
    category_breakdown?: CategoryBreakdown[];
  };
  verified: boolean;
}

export interface CategorizationIssue {
  transaction_index: number;
  original_category: string;
  suggested_category: string;
  reason: string;
  confidence: number;
}

export interface CleanResponse {
  cleaned_transactions: Transaction[];
  issues: CategorizationIssue[];
  fixes_applied: number;
}

export interface Adjustment {
  category: string;
  reduction_percent: number;
}

export interface SimulateResponse {
  projected_footprint: number;
  projected_amount: number;
  projected_breakdown: CategoryBreakdown[];
  projected_badge: string;
}

export interface OptimizeResponse {
  suggested_adjustments: Adjustment[];
  projected_footprint: number;
  projected_badge: string;
  projected_breakdown: CategoryBreakdown[];
  message?: string;
}

export interface Task {
  task_id: string;
  category: string;
  text: string;
  status: 'pending' | 'done' | 'snoozed' | 'skipped';
  estimated_savings: number;
}

export interface Plan {
  plan_id: string;
  created_at: string;
  total_footprint: number;
  tasks: Task[];
  completed_tasks: number;
  total_tasks: number;
}

