from typing import List, Dict, Any


async def search_knowledge_base(query: str) -> List[Dict[str, Any]]:
    """Search knowledge base articles for matching context."""
    return []


async def create_support_ticket(title: str, description: str, priority: str = "medium") -> Dict[str, Any]:
    """Create a support ticket in the database or external issue tracker."""
    return {"id": "mock-ticket-id", "title": title, "status": "open"}

