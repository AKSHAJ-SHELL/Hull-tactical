from fastapi import APIRouter
from app.api.v1.endpoints import auth, messages, schedule, tasks, ml, connectors, chat, digest, deadline_radar, travel, meeting_prep, followup_tracker, contextual_reminders, document_summaries, expense_logging, user, smart_delegation, energy_scheduling, conflict_resolution

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix='/auth', tags=['Authentication'])
api_router.include_router(messages.router, prefix='/messages', tags=['Messages'])
api_router.include_router(schedule.router, prefix='/schedule', tags=['Schedule'])
api_router.include_router(tasks.router, prefix='/tasks', tags=['Tasks'])
api_router.include_router(ml.router, prefix='/ml', tags=['ML Models'])
api_router.include_router(connectors.router, prefix='/connectors', tags=['Connectors'])
api_router.include_router(chat.router, prefix='/chat', tags=['Conversational Secretary'])
api_router.include_router(digest.router, prefix='/digest', tags=['Daily Digest'])
api_router.include_router(deadline_radar.router, prefix='/deadline-radar', tags=['Deadline Radar'])
api_router.include_router(travel.router, prefix='/travel', tags=['Travel Coordination'])
api_router.include_router(meeting_prep.router, prefix='/meeting-prep', tags=['Meeting Prep Packets'])
api_router.include_router(followup_tracker.router, prefix='/followup-tracker', tags=['Follow-Up Tracker'])
api_router.include_router(contextual_reminders.router, prefix='/contextual-reminders', tags=['Contextual Reminders'])
api_router.include_router(document_summaries.router, prefix='/document-summaries', tags=['Document Summaries'])
api_router.include_router(expense_logging.router, prefix='/expense-logging', tags=['Expense Logging'])
api_router.include_router(user.router, prefix='/user', tags=['User Management'])
api_router.include_router(smart_delegation.router, prefix='/smart-delegation', tags=['Smart Delegation'])
api_router.include_router(energy_scheduling.router, prefix='/energy-scheduling', tags=['Energy-Aware Scheduling'])
api_router.include_router(conflict_resolution.router, prefix='/conflict-resolution', tags=['Conflict Resolution'])
