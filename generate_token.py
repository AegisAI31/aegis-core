"""Generate test JWT token for API testing."""

from jose import jwt
from datetime import datetime, timedelta, UTC
from src.config import get_settings

settings = get_settings()


def generate_test_token(user_id: str = "test-user-123", status: str = "active") -> str:
    """
    Generate a test JWT token.
    
    Args:
        user_id: User identifier
        status: User status (active/inactive)
        
    Returns:
        JWT token string
    """
    payload = {
        "sub": user_id,
        "status": status,
        "exp": datetime.now(UTC) + timedelta(hours=24)
    }
    
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return token


if __name__ == "__main__":
    token = generate_test_token()
    print("\n" + "="*80)
    print("TEST JWT TOKEN")
    print("="*80)
    print(f"\n{token}\n")
    print("="*80)
    print("\nUse this token in your requests:")
    print(f'Authorization: Bearer {token}')
    print("="*80 + "\n")
    
    # Also generate an inactive user token for testing 403
    inactive_token = generate_test_token(user_id="inactive-user", status="inactive")
    print("\nINACTIVE USER TOKEN (for testing 403):")
    print(f"{inactive_token}\n")
