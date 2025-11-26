'use client';

import { useState, useEffect } from 'react';
import { Task, Plan } from '@/lib/types';
import { generatePlan, updateTaskStatus } from '@/lib/api';

interface GreenCoachProps {
  totalFootprint: number;
  categoryBreakdown: any[];
}

export default function GreenCoach({ totalFootprint, categoryBreakdown }: GreenCoachProps) {
  const [plan, setPlan] = useState<Plan | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadPlan();
  }, [totalFootprint]);

  const loadPlan = async () => {
    setIsLoading(true);
    setError(null);

    try {
      // Check if there's an existing plan in sessionStorage
      const existingPlanId = sessionStorage.getItem('currentPlanId');
      
      const newPlan = await generatePlan(
        totalFootprint,
        categoryBreakdown,
        existingPlanId || undefined
      );
      
      setPlan(newPlan);
      sessionStorage.setItem('currentPlanId', newPlan.plan_id);
    } catch (err: any) {
      setError(err.message || 'Failed to load plan');
    } finally {
      setIsLoading(false);
    }
  };

  const handleTaskStatusChange = async (taskId: string, newStatus: 'pending' | 'done' | 'snoozed' | 'skipped') => {
    if (!plan) return;

    try {
      const updatedPlan = await updateTaskStatus(plan.plan_id, taskId, newStatus);
      setPlan(updatedPlan);
    } catch (err: any) {
      console.error('Failed to update task status:', err);
    }
  };

  const getTaskIcon = (category: string) => {
    switch (category.toLowerCase()) {
      case 'transport':
        return '🚗';
      case 'food':
        return '🌱';
      case 'energy':
        return '⚡';
      case 'shopping':
        return '🛍️';
      case 'entertainment':
        return '🎬';
      default:
        return '✅';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'done':
        return 'text-success';
      case 'snoozed':
        return 'text-warning';
      case 'skipped':
        return 'text-text-secondary';
      default:
        return 'text-text-primary';
    }
  };

  if (isLoading) {
    return (
      <div className="card">
        <div className="text-center py-8">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary mb-4"></div>
          <p className="text-text-secondary">Generating your plan...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card bg-red-50 border border-red-200">
        <p className="text-red-800">{error}</p>
      </div>
    );
  }

  if (!plan) {
    return null;
  }

  const completionRate = plan.total_tasks > 0 
    ? Math.round((plan.completed_tasks / plan.total_tasks) * 100) 
    : 0;
  
  const totalSavings = plan.tasks
    .filter((t) => t.status === 'done')
    .reduce((sum, t) => sum + t.estimated_savings, 0);

  return (
    <div className="card mb-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-heading font-bold text-text-primary mb-2">
            Your 7-Day Green Plan
          </h2>
          <p className="text-text-secondary">
            Personalized actions to reduce your carbon footprint
          </p>
        </div>
        <div className="text-right">
          <div className="text-2xl font-heading font-bold text-primary">
            {completionRate}%
          </div>
          <p className="text-xs text-text-secondary">Complete</p>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="mb-6">
        <div className="flex justify-between text-sm text-text-secondary mb-2">
          <span>{plan.completed_tasks} of {plan.total_tasks} tasks completed</span>
          <span>Est. {totalSavings.toFixed(1)} kg CO₂ saved</span>
        </div>
        <div className="w-full bg-secondary/20 rounded-full h-3">
          <div
            className="bg-primary h-3 rounded-full transition-all duration-300"
            style={{ width: `${completionRate}%` }}
          ></div>
        </div>
      </div>

      {/* Tasks List */}
      <div className="space-y-3 mb-6">
        {plan.tasks.map((task) => (
          <div
            key={task.task_id}
            className={`border rounded-card p-4 transition-colors ${
              task.status === 'done'
                ? 'border-success/30 bg-success/5'
                : 'border-secondary/30 bg-card'
            }`}
          >
            <div className="flex items-start gap-3">
              <div className="flex items-center gap-3 flex-1">
                <span className="text-2xl">{getTaskIcon(task.category)}</span>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <p className={`font-medium ${task.status === 'done' ? 'line-through text-text-secondary' : 'text-text-primary'}`}>
                      {task.text}
                    </p>
                    {task.status === 'done' && (
                      <span className="text-success text-sm">✓</span>
                    )}
                  </div>
                  <div className="flex items-center gap-4 text-xs">
                    <span className="text-text-secondary">{task.category}</span>
                    <span className="text-primary font-semibold">
                      Est. {task.estimated_savings.toFixed(1)} kg CO₂
                    </span>
                  </div>
                </div>
              </div>

              <div className="flex gap-2">
                {task.status !== 'done' && (
                  <>
                    <button
                      onClick={() => handleTaskStatusChange(task.task_id, 'done')}
                      className="px-3 py-1 text-xs bg-success/20 text-success rounded-button hover:bg-success/30 transition-colors"
                      title="Mark as done"
                    >
                      Done
                    </button>
                    <button
                      onClick={() => handleTaskStatusChange(task.task_id, 'snoozed')}
                      className="px-3 py-1 text-xs bg-warning/20 text-warning rounded-button hover:bg-warning/30 transition-colors"
                      title="Snooze"
                    >
                      Later
                    </button>
                    <button
                      onClick={() => handleTaskStatusChange(task.task_id, 'skipped')}
                      className="px-3 py-1 text-xs bg-text-secondary/20 text-text-secondary rounded-button hover:bg-text-secondary/30 transition-colors"
                      title="Skip"
                    >
                      Skip
                    </button>
                  </>
                )}
                {task.status === 'done' && (
                  <button
                    onClick={() => handleTaskStatusChange(task.task_id, 'pending')}
                    className="px-3 py-1 text-xs bg-secondary/20 text-text-secondary rounded-button hover:bg-secondary/30 transition-colors"
                    title="Undo"
                  >
                    Undo
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Summary */}
      {plan.completed_tasks > 0 && (
        <div className="border-t border-secondary/20 pt-4">
          <div className="bg-success/10 rounded-card p-4">
            <p className="text-sm text-text-secondary mb-1">
              You've completed {plan.completed_tasks} task{plan.completed_tasks !== 1 ? 's' : ''} this week!
            </p>
            <p className="text-lg font-heading font-bold text-success">
              Estimated savings: {totalSavings.toFixed(2)} kg CO₂
            </p>
          </div>
        </div>
      )}
    </div>
  );
}

