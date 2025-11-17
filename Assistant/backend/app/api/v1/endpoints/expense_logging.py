from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class Expense(BaseModel):
	id: str
	amount: float
	currency: str
	description: str
	category: str
	subcategory: Optional[str] = None
	date: str
	merchant: str
	location: Optional[str] = None
	payment_method: str
	receipt_image: Optional[str] = None
	receipt_text: Optional[str] = None
	status: str  # pending, approved, rejected, reimbursed
	created_at: str
	updated_at: str
	tags: List[str]
	notes: Optional[str] = None
	project: Optional[str] = None
	client: Optional[str] = None
	expense_type: str  # business, personal, mixed
	reimbursable: bool
	receipt_source: str  # email, manual, ocr, api
	confidence_score: float
	ai_extracted: bool
	duplicate_of: Optional[str] = None
	attachments: Optional[List[str]] = None

class CreateExpenseRequest(BaseModel):
	amount: float
	currency: str = "USD"
	description: str
	category: str
	subcategory: Optional[str] = None
	date: str
	merchant: str
	location: Optional[str] = None
	payment_method: str = "credit_card"
	notes: Optional[str] = None
	project: Optional[str] = None
	client: Optional[str] = None
	expense_type: str = "business"
	reimbursable: bool = True
	tags: List[str] = []

class ExpenseAnalytics(BaseModel):
	total_expenses: int
	total_amount: float
	average_expense: float
	expenses_by_category: Dict[str, Dict[str, Any]]
	expenses_by_month: Dict[str, Dict[str, Any]]
	top_merchants: List[Dict[str, Any]]
	payment_methods: Dict[str, Dict[str, Any]]
	reimbursement_rate: float
	duplicate_rate: float

@router.get("/", response_model=List[Expense])
async def get_expenses():
	"""Get all expenses"""
	try:
		# In a real implementation, this would fetch from database
		expenses = [
			Expense(
				id="expense_1",
				amount=45.67,
				currency="USD",
				description="Business lunch with client",
				category="meals",
				subcategory="client_entertainment",
				date="2024-12-14",
				merchant="The Bistro Downtown",
				location="San Francisco, CA",
				payment_method="credit_card",
				receipt_image="/receipts/lunch_receipt.jpg",
				receipt_text="The Bistro Downtown\n123 Main St\nSan Francisco, CA\n\nBusiness Lunch - $45.67\nTax: $3.65\nTotal: $49.32",
				status="approved",
				created_at="2024-12-14T12:30:00Z",
				updated_at="2024-12-14T12:30:00Z",
				tags=["client", "lunch", "business"],
				notes="Meeting with potential client to discuss project requirements",
				project="AI Secretary v2.0",
				client="TechCorp Inc",
				expense_type="business",
				reimbursable=True,
				receipt_source="email",
				confidence_score=0.95,
				ai_extracted=True,
				attachments=["receipt_lunch_20241214.pdf"]
			),
			Expense(
				id="expense_2",
				amount=129.99,
				currency="USD",
				description="Monthly software subscription",
				category="software",
				subcategory="subscription",
				date="2024-12-01",
				merchant="Adobe Creative Cloud",
				location="Online",
				payment_method="credit_card",
				receipt_image="/receipts/adobe_receipt.jpg",
				receipt_text="Adobe Creative Cloud\nMonthly Subscription\n$129.99\nBilled on Dec 1, 2024",
				status="reimbursed",
				created_at="2024-12-01T00:00:00Z",
				updated_at="2024-12-05T10:15:00Z",
				tags=["software", "subscription", "monthly"],
				notes="Design software for project work",
				project="AI Secretary v2.0",
				expense_type="business",
				reimbursable=True,
				receipt_source="email",
				confidence_score=0.98,
				ai_extracted=True,
				attachments=["adobe_invoice_20241201.pdf"]
			),
			Expense(
				id="expense_3",
				amount=89.50,
				currency="USD",
				description="Uber ride to client meeting",
				category="travel",
				subcategory="transportation",
				date="2024-12-13",
				merchant="Uber",
				location="San Francisco, CA",
				payment_method="credit_card",
				receipt_image="/receipts/uber_receipt.jpg",
				receipt_text="Uber Trip\nFrom: Office\nTo: Client Office\nFare: $89.50\nTip: $10.00\nTotal: $99.50",
				status="pending",
				created_at="2024-12-13T14:20:00Z",
				updated_at="2024-12-13T14:20:00Z",
				tags=["transportation", "client", "uber"],
				notes="Ride to client meeting downtown",
				project="AI Secretary v2.0",
				client="TechCorp Inc",
				expense_type="business",
				reimbursable=True,
				receipt_source="email",
				confidence_score=0.92,
				ai_extracted=True,
				attachments=["uber_receipt_20241213.pdf"]
			),
			Expense(
				id="expense_4",
				amount=25.00,
				currency="USD",
				description="Office supplies - notebooks and pens",
				category="office",
				subcategory="supplies",
				date="2024-12-12",
				merchant="Office Depot",
				location="San Francisco, CA",
				payment_method="credit_card",
				receipt_image="/receipts/office_depot_receipt.jpg",
				receipt_text="Office Depot\nNotebooks (3x) - $15.00\nPens (2x) - $8.00\nTax: $2.00\nTotal: $25.00",
				status="approved",
				created_at="2024-12-12T16:45:00Z",
				updated_at="2024-12-12T16:45:00Z",
				tags=["office", "supplies", "stationery"],
				notes="Basic office supplies for team",
				expense_type="business",
				reimbursable=True,
				receipt_source="manual",
				confidence_score=1.0,
				ai_extracted=False,
				attachments=["office_depot_receipt_20241212.pdf"]
			),
			Expense(
				id="expense_5",
				amount=150.00,
				currency="USD",
				description="Team dinner after project completion",
				category="meals",
				subcategory="team_building",
				date="2024-12-10",
				merchant="The Golden Dragon",
				location="San Francisco, CA",
				payment_method="credit_card",
				receipt_image="/receipts/dinner_receipt.jpg",
				receipt_text="The Golden Dragon\nTeam Dinner\nAppetizers: $25.00\nMain Courses: $100.00\nDesserts: $15.00\nTax: $10.00\nTotal: $150.00",
				status="approved",
				created_at="2024-12-10T19:30:00Z",
				updated_at="2024-12-10T19:30:00Z",
				tags=["team", "dinner", "celebration"],
				notes="Celebrating successful project completion",
				project="AI Secretary v1.0",
				expense_type="business",
				reimbursable=True,
				receipt_source="email",
				confidence_score=0.88,
				ai_extracted=True,
				attachments=["dinner_receipt_20241210.pdf"]
			)
		]
		
		return expenses
		
	except Exception as e:
		logger.error(f"Error fetching expenses: {e}")
		raise HTTPException(status_code=500, detail="Error fetching expenses")

@router.post("/", response_model=Expense)
async def create_expense(request: CreateExpenseRequest):
	"""Create a new expense"""
	try:
		expense_id = f"expense_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
		
		expense = Expense(
			id=expense_id,
			amount=request.amount,
			currency=request.currency,
			description=request.description,
			category=request.category,
			subcategory=request.subcategory,
			date=request.date,
			merchant=request.merchant,
			location=request.location,
			payment_method=request.payment_method,
			status="pending",
			created_at=datetime.now().isoformat(),
			updated_at=datetime.now().isoformat(),
			tags=request.tags,
			notes=request.notes,
			project=request.project,
			client=request.client,
			expense_type=request.expense_type,
			reimbursable=request.reimbursable,
			receipt_source="manual",
			confidence_score=1.0,
			ai_extracted=False
		)
		
		logger.info(f"Created expense: {expense_id}")
		return expense
		
	except Exception as e:
		logger.error(f"Error creating expense: {e}")
		raise HTTPException(status_code=500, detail="Error creating expense")

@router.patch("/{expense_id}", response_model=Expense)
async def update_expense(expense_id: str, updates: Dict[str, Any]):
	"""Update an expense"""
	try:
		# In a real implementation, this would update the database
		# For now, return a mock updated expense
		updated_expense = Expense(
			id=expense_id,
			amount=updates.get("amount", 0.0),
			currency=updates.get("currency", "USD"),
			description=updates.get("description", "Updated expense"),
			category=updates.get("category", "other"),
			subcategory=updates.get("subcategory"),
			date=updates.get("date", datetime.now().isoformat().split('T')[0]),
			merchant=updates.get("merchant", "Unknown"),
			location=updates.get("location"),
			payment_method=updates.get("payment_method", "credit_card"),
			status=updates.get("status", "pending"),
			created_at="2024-12-14T12:30:00Z",
			updated_at=datetime.now().isoformat(),
			tags=updates.get("tags", []),
			notes=updates.get("notes"),
			project=updates.get("project"),
			client=updates.get("client"),
			expense_type=updates.get("expense_type", "business"),
			reimbursable=updates.get("reimbursable", True),
			receipt_source="manual",
			confidence_score=1.0,
			ai_extracted=False
		)
		
		logger.info(f"Updated expense: {expense_id}")
		return updated_expense
		
	except Exception as e:
		logger.error(f"Error updating expense: {e}")
		raise HTTPException(status_code=500, detail="Error updating expense")

@router.delete("/{expense_id}")
async def delete_expense(expense_id: str):
	"""Delete an expense"""
	try:
		# In a real implementation, this would delete from database
		logger.info(f"Deleted expense: {expense_id}")
		return {"message": "Expense deleted successfully"}
		
	except Exception as e:
		logger.error(f"Error deleting expense: {e}")
		raise HTTPException(status_code=500, detail="Error deleting expense")

@router.get("/analytics", response_model=ExpenseAnalytics)
async def get_expense_analytics():
	"""Get expense analytics"""
	try:
		analytics = ExpenseAnalytics(
			total_expenses=5,
			total_amount=440.16,
			average_expense=88.03,
			expenses_by_category={
				"meals": {"count": 2, "amount": 195.67},
				"software": {"count": 1, "amount": 129.99},
				"travel": {"count": 1, "amount": 89.50},
				"office": {"count": 1, "amount": 25.00}
			},
			expenses_by_month={
				"2024-12": {"count": 5, "amount": 440.16}
			},
			top_merchants=[
				{"name": "The Bistro Downtown", "count": 1, "amount": 45.67},
				{"name": "Adobe Creative Cloud", "count": 1, "amount": 129.99},
				{"name": "Uber", "count": 1, "amount": 89.50},
				{"name": "Office Depot", "count": 1, "amount": 25.00},
				{"name": "The Golden Dragon", "count": 1, "amount": 150.00}
			],
			payment_methods={
				"credit_card": {"count": 5, "amount": 440.16}
			},
			reimbursement_rate=0.8,
			duplicate_rate=0.0
		)
		
		return analytics
		
	except Exception as e:
		logger.error(f"Error fetching expense analytics: {e}")
		raise HTTPException(status_code=500, detail="Error fetching expense analytics")

@router.post("/process-receipt")
async def process_receipt_from_email(email_data: Dict[str, Any]):
	"""Process receipt from email attachment"""
	try:
		# In a real implementation, this would:
		# 1. Extract receipt image/text from email
		# 2. Use OCR to extract text
		# 3. Use AI to parse expense details
		# 4. Create expense record
		
		receipt_id = f"receipt_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
		
		# Mock AI processing
		processed_expense = Expense(
			id=receipt_id,
			amount=45.67,
			currency="USD",
			description="Business lunch with client",
			category="meals",
			subcategory="client_entertainment",
			date=datetime.now().isoformat().split('T')[0],
			merchant="The Bistro Downtown",
			location="San Francisco, CA",
			payment_method="credit_card",
			receipt_image="/receipts/extracted_receipt.jpg",
			receipt_text="Extracted receipt text...",
			status="pending",
			created_at=datetime.now().isoformat(),
			updated_at=datetime.now().isoformat(),
			tags=["ai_extracted", "email"],
			expense_type="business",
			reimbursable=True,
			receipt_source="email",
			confidence_score=0.92,
			ai_extracted=True
		)
		
		logger.info(f"Processed receipt from email: {receipt_id}")
		return {
			"expense": processed_expense,
			"status": "processed",
			"message": "Receipt processed successfully"
		}
		
	except Exception as e:
		logger.error(f"Error processing receipt: {e}")
		raise HTTPException(status_code=500, detail="Error processing receipt")

@router.post("/detect-duplicates")
async def detect_duplicate_expenses():
	"""Detect potential duplicate expenses"""
	try:
		# In a real implementation, this would:
		# 1. Compare expenses by amount, merchant, date
		# 2. Use ML to detect similar expenses
		# 3. Flag potential duplicates for review
		
		duplicates = [
			{
				"expense_ids": ["expense_1", "expense_6"],
				"similarity_score": 0.95,
				"reason": "Same amount, merchant, and date",
				"status": "pending_review"
			}
		]
		
		logger.info("Detected potential duplicate expenses")
		return {
			"duplicates": duplicates,
			"total_checked": 5,
			"duplicates_found": 1
		}
		
	except Exception as e:
		logger.error(f"Error detecting duplicates: {e}")
		raise HTTPException(status_code=500, detail="Error detecting duplicates")

@router.post("/bulk-approve")
async def bulk_approve_expenses(expense_ids: List[str]):
	"""Bulk approve multiple expenses"""
	try:
		# In a real implementation, this would update multiple expenses
		approved_count = len(expense_ids)
		
		logger.info(f"Bulk approved {approved_count} expenses")
		return {
			"approved_count": approved_count,
			"status": "success",
			"message": f"Successfully approved {approved_count} expenses"
		}
		
	except Exception as e:
		logger.error(f"Error bulk approving expenses: {e}")
		raise HTTPException(status_code=500, detail="Error bulk approving expenses")

@router.get("/export")
async def export_expenses(format: str = "csv"):
	"""Export expenses in various formats"""
	try:
		# In a real implementation, this would:
		# 1. Fetch all expenses from database
		# 2. Format data according to requested format
		# 3. Generate downloadable file
		
		export_data = {
			"format": format,
			"total_expenses": 5,
			"total_amount": 440.16,
			"export_date": datetime.now().isoformat(),
			"download_url": f"/api/v1/expense-logging/download/expenses_{datetime.now().strftime('%Y%m%d')}.{format}"
		}
		
		logger.info(f"Exported expenses in {format} format")
		return export_data
		
	except Exception as e:
		logger.error(f"Error exporting expenses: {e}")
		raise HTTPException(status_code=500, detail="Error exporting expenses")

@router.post("/categories/suggest")
async def suggest_expense_category(description: str, amount: float):
	"""Suggest expense category based on description and amount"""
	try:
		# In a real implementation, this would use ML to suggest categories
		suggestions = [
			{"category": "meals", "confidence": 0.85, "reason": "Contains food-related keywords"},
			{"category": "travel", "confidence": 0.72, "reason": "Amount suggests transportation"},
			{"category": "office", "confidence": 0.45, "reason": "Low confidence match"}
		]
		
		logger.info(f"Suggested categories for: {description}")
		return {
			"suggestions": suggestions,
			"top_suggestion": suggestions[0]
		}
		
	except Exception as e:
		logger.error(f"Error suggesting categories: {e}")
		raise HTTPException(status_code=500, detail="Error suggesting categories")
