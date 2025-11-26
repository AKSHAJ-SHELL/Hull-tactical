/**
 * API client functions for communicating with FastAPI backend
 */

import { Transaction, CarbonScore, Badge, VerificationData, CategoryBreakdown, CleanResponse, Adjustment, SimulateResponse, OptimizeResponse, Plan, Task } from './types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function scoreTransactions(transactions: Transaction[]): Promise<CarbonScore> {
  const response = await fetch(`${API_BASE_URL}/api/score`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ transactions }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to score transactions');
  }

  return response.json();
}

export async function generateBadge(
  total_footprint: number,
  category_breakdown: CategoryBreakdown[]
): Promise<Badge> {
  const response = await fetch(`${API_BASE_URL}/api/badge`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      total_footprint,
      category_breakdown,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to generate badge');
  }

  return response.json();
}

export async function verifyBadge(hash: string): Promise<VerificationData> {
  const response = await fetch(`${API_BASE_URL}/api/verify/${hash}`);

  if (!response.ok) {
    if (response.status === 404) {
      throw new Error('Badge not found');
    }
    const error = await response.json();
    throw new Error(error.detail || 'Failed to verify badge');
  }

  return response.json();
}

export async function cleanTransactions(transactions: Transaction[]): Promise<CleanResponse> {
  const response = await fetch(`${API_BASE_URL}/api/clean`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ transactions }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to clean transactions');
  }

  return response.json();
}

export async function simulateFootprint(
  category_breakdown: CategoryBreakdown[],
  adjustments: Adjustment[]
): Promise<SimulateResponse> {
  const response = await fetch(`${API_BASE_URL}/api/simulate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      category_breakdown,
      adjustments,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to simulate footprint');
  }

  return response.json();
}

export async function optimizeForBadge(
  category_breakdown: CategoryBreakdown[],
  target_badge: string = 'A',
  max_reduction_per_category: number = 30.0
): Promise<OptimizeResponse> {
  const response = await fetch(`${API_BASE_URL}/api/simulate/optimize`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      category_breakdown,
      target_badge,
      max_reduction_per_category,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to optimize for badge');
  }

  return response.json();
}

export async function generatePlan(
  total_footprint: number,
  category_breakdown: CategoryBreakdown[],
  plan_id?: string
): Promise<Plan> {
  const response = await fetch(`${API_BASE_URL}/api/coach/plan`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      total_footprint,
      category_breakdown,
      plan_id,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to generate plan');
  }

  return response.json();
}

export async function updateTaskStatus(
  plan_id: string,
  task_id: string,
  status: 'pending' | 'done' | 'snoozed' | 'skipped'
): Promise<Plan> {
  const response = await fetch(`${API_BASE_URL}/api/coach/plan/${plan_id}/status`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      task_id,
      status,
    }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to update task status');
  }

  return response.json();
}

