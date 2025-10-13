# Authentication System Documentation

## Overview

This document provides a comprehensive guide to understanding the authentication system in the Apartment Management Backend API. The system implements JWT-based authentication with role-based access control (RBAC) for managing admin and resident users.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Core Components](#core-components)
3. [Authentication Flow](#authentication-flow)
4. [Security Mechanisms](#security-mechanisms)
5. [API Endpoints](#api-endpoints)
6. [Usage Examples](#usage-examples)
7. [Configuration](#configuration)
8. [Troubleshooting](#troubleshooting)

## Architecture Overview

The authentication system follows a layered architecture pattern:

```
┌─────────────────────────────────────────────────────────────┐
│                    API Layer (Router)                      │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              /auth endpoints                         │   │
│  │  • /login/access-token                              │   │
│  │  • /login/test-token                                │   │
│  │  • /password-recovery/{username}                    │   │
│  │  • /reset-password/                                 │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                 Service Layer (Business Logic)               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                AuthService                           │   │
│  │  • login()                                          │   │
│  │  • recover_password()                               │   │
│  │  • reset_password()                                 │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                Repository Layer (Data Access)                │
│  ┌─────────────────────────────────────────────────────┐   │
│  │               AuthRepository                        │   │
│  │  • authenticate()                                  │   │
│  │  • get_user_by_username()                          │   │
│  │  • create_user()                                   │   │
│  │  • update_user()                                   │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                    Security Layer                           │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Core Security                          │   │
│  │  • JWT token creation/verification                  │   │
│  │  • Password hashing (bcrypt)                        │   │
│  │  • Token validation                                 │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Models (`app/v1/features/auth/models.py`)

The authentication models define the data structures for users and authentication-related schemas:

#### User Model
```python
class User(UserBase, table=True):
    __tablename__ = "users"
    
    user_id: int = Field(primary_key=True, default=None)
    username: str = Field(unique=True, index=True, max_length=64)
    password_hash: str = Field(max_length=255)
    role: UserRole = Field(description="admin or resident")
    household_id: Optional[int] = Field(default=None, foreign_key="households.household_id")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
```

#### Key Schemas
- **UserCreate**: For user registration with password validation
- **UserUpdate**: For updating user information
- **UserPublic**: Public user information (excludes password)
- **Token**: JWT access token response
- **TokenPayload**: JWT token payload structure
- **NewPassword**: Password reset request
- **UpdatePassword**: Password change request

### 2. Repository (`app/v1/features/auth/repository.py`)

The repository handles all database operations for authentication:

#### Key Methods
- `authenticate(username, password)`: Validates user credentials
- `get_user_by_username(username)`: Retrieves user by username
- `get_user_by_id(user_id)`: Retrieves user by ID
- `create_user(user_create)`: Creates new user with hashed password
- `update_user(db_user, user_in)`: Updates user information

#### Security Features
- Password hashing using bcrypt
- Username uniqueness validation
- Transaction rollback on errors

### 3. Service (`app/v1/features/auth/service.py`)

The service layer contains business logic for authentication operations:

#### Key Methods
- `login(username, password)`: Authenticates user and returns JWT token
- `recover_password(username)`: Generates password reset token
- `reset_password(body)`: Resets password using token

#### Security Features
- Token expiration management
- Vietnamese error messages for user-friendly responses
- Password reset token validation

### 4. Router (`app/v1/features/auth/router.py`)

The router defines the API endpoints for authentication:

#### Endpoints
- `POST /auth/login/access-token`: OAuth2 compatible login
- `POST /auth/login/test-token`: Test token validity
- `POST /auth/password-recovery/{username}`: Request password reset
- `POST /auth/reset-password/`: Reset password with token

### 5. Dependencies (`app/v1/features/auth/dependencies.py`)

Dependency injection functions for the authentication system:

#### Functions
- `get_auth_repository(session)`: Provides AuthRepository instance
- `get_auth_service(repository)`: Provides AuthService instance

### 6. Utilities (`app/v1/features/auth/utils.py`)

Utility functions for password reset token management:

#### Functions
- `generate_password_reset_token(username)`: Creates JWT reset token
- `verify_password_reset_token(token)`: Validates reset token

#### Token Features
- 1-hour expiration
- Unique token ID (JTI)
- Type-specific tokens ("password_reset")

### 7. Core Security (`app/core/security.py`)

Core security functions used throughout the application:

#### Functions
- `create_access_token(subject, expires_delta)`: Creates JWT access token
- `verify_password(plain_password, hashed_password)`: Validates password
- `get_password_hash(password)`: Hashes password with bcrypt
- `verify_token(token)`: Validates JWT token

### 8. Dependencies (`app/core/deps.py`)

Core dependency functions for authentication and authorization:

#### Key Dependencies
- `get_current_user(session, token)`: Gets authenticated user from JWT
- `get_current_active_superuser(current_user)`: Validates admin role
- `get_current_admin_user(session, token)`: Gets admin user in one step

#### Type Aliases
- `CurrentUser`: Type alias for authenticated user dependency
- `CurrentAdminUser`: Type alias for admin user dependency
- `SessionDep`: Type alias for database session dependency
- `TokenDep`: Type alias for JWT token dependency

### 9. Middleware (`app/core/middleware/auth.py`)

Authentication middleware for protecting routes:

#### Features
- Automatic token validation for protected paths
- Excludes health checks and documentation endpoints
- Adds user information to request state
- Handles various authentication errors

## Authentication Flow

### 1. User Login Flow

```mermaid
sequenceDiagram
    participant Client
    participant Router
    participant Service
    participant Repository
    participant Security
    participant Database

    Client->>Router: POST /auth/login/access-token
    Note over Client,Router: {username, password}
    
    Router->>Service: login(username, password)
    Service->>Repository: authenticate(username, password)
    
    Repository->>Database: SELECT user WHERE username = ?
    Database-->>Repository: User data
    
    Repository->>Security: verify_password(password, hash)
    Security-->>Repository: boolean
    
    Repository-->>Service: User object or None
    
    alt Authentication Success
        Service->>Security: create_access_token(user_id, expires_delta)
        Security-->>Service: JWT token
        Service-->>Router: Token object
        Router-->>Client: {access_token, token_type: "bearer"}
    else Authentication Failure
        Service-->>Router: HTTPException 400
        Router-->>Client: Error message
    end
```

### 2. Protected Endpoint Access Flow

```mermaid
sequenceDiagram
    participant Client
    participant Middleware
    participant Dependencies
    participant Security
    participant Database
    participant Endpoint

    Client->>Middleware: GET /api/v1/protected-endpoint
    Note over Client,Middleware: Authorization: Bearer <token>
    
    Middleware->>Security: verify_token(token)
    Security-->>Middleware: Token payload
    
    Middleware->>Endpoint: Request with user_id in state
    
    Endpoint->>Dependencies: get_current_user(session, token)
    Dependencies->>Security: jwt.decode(token)
    Security-->>Dependencies: Token payload
    
    Dependencies->>Database: SELECT user WHERE id = ?
    Database-->>Dependencies: User object
    
    Dependencies-->>Endpoint: CurrentUser object
    Endpoint-->>Client: Protected resource
```

### 3. Password Reset Flow

```mermaid
sequenceDiagram
    participant Client
    participant Router
    participant Service
    participant Utils
    participant Security

    Client->>Router: POST /auth/password-recovery/{username}
    Router->>Service: recover_password(username)
    Service->>Utils: generate_password_reset_token(username)
    Utils->>Security: jwt.encode(token_data, secret)
    Security-->>Utils: Reset token
    Utils-->>Service: Reset token
    Service-->>Router: Message with token
    Router-->>Client: Password reset token

    Note over Client: User receives token (via email/SMS in production)

    Client->>Router: POST /auth/reset-password/
    Note over Client,Router: {token, new_password}
    
    Router->>Service: reset_password(body)
    Service->>Utils: verify_password_reset_token(token)
    Utils->>Security: jwt.decode(token)
    Security-->>Utils: Token payload
    Utils-->>Service: Username or None
    
    alt Valid Token
        Service->>Security: get_password_hash(new_password)
        Security-->>Service: Hashed password
        Service->>Database: UPDATE user SET password_hash = ?
        Service-->>Router: Success message
        Router-->>Client: Password updated successfully
    else Invalid Token
        Service-->>Router: HTTPException 400
        Router-->>Client: Invalid token error
    end
```

## Security Mechanisms

### 1. Password Security

- **Hashing Algorithm**: bcrypt with automatic salt generation
- **Password Requirements**: Minimum 8 characters, maximum 40 characters
- **Storage**: Passwords are never stored in plain text

### 2. JWT Token Security

- **Algorithm**: HS256 (HMAC with SHA-256)
- **Secret Key**: Configurable via environment variables
- **Expiration**: Configurable token lifetime (default: 30 minutes)
- **Token Structure**:
  ```json
  {
    "sub": "user_id",
    "exp": "expiration_timestamp",
    "iat": "issued_at_timestamp"
  }
  ```

### 3. Password Reset Security

- **Token Expiration**: 1 hour
- **Unique Token ID**: Each token has a unique JTI
- **Token Type**: Specific token type ("password_reset")
- **Single Use**: Tokens should be invalidated after use

### 4. Role-Based Access Control

- **Admin Role**: Full system access
- **Resident Role**: Limited to household-specific operations
- **Middleware Protection**: Automatic route protection
- **Dependency Injection**: Easy role checking in endpoints

### 5. Request Protection

- **OAuth2 Password Bearer**: Standard authentication scheme
- **Automatic Validation**: Middleware validates all protected routes
- **Error Handling**: Consistent error responses
- **Request State**: User information available in request state

## API Endpoints

### Authentication Endpoints

#### 1. Login
```http
POST /api/v1/auth/login/access-token
Content-Type: application/x-www-form-urlencoded

username=your_username&password=your_password
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

#### 2. Test Token
```http
POST /api/v1/auth/login/test-token
Authorization: Bearer <your_token>
```

**Response:**
```json
{
  "user_id": 1,
  "username": "admin",
  "role": "admin",
  "household_id": null,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

#### 3. Password Recovery
```http
POST /api/v1/auth/password-recovery/{username}
```

**Response:**
```json
{
  "message": "Password reset token: eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

#### 4. Reset Password
```http
POST /api/v1/auth/reset-password/
Content-Type: application/json

{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "new_password": "new_secure_password"
}
```

**Response:**
```json
{
  "message": "Password updated successfully"
}
```

## Usage Examples

### 1. Protecting an Endpoint

```python
from fastapi import APIRouter, Depends
from app.core.deps import CurrentUser

router = APIRouter()

@router.get("/profile")
def get_profile(current_user: CurrentUser):
    """Get current user profile - requires authentication"""
    return {
        "user_id": current_user.user_id,
        "username": current_user.username,
        "role": current_user.role,
        "household_id": current_user.household_id
    }
```

### 2. Admin-Only Endpoint

```python
from fastapi import APIRouter, Depends
from app.core.deps import CurrentAdminUser

router = APIRouter()

@router.get("/admin/users")
def get_all_users(current_admin: CurrentAdminUser):
    """Get all users - requires admin role"""
    # Only admins can access this endpoint
    return {"message": "Admin access granted"}
```

### 3. Role-Based Logic

```python
from fastapi import APIRouter, Depends, HTTPException
from app.core.deps import CurrentUser
from app.core.models import UserRole

router = APIRouter()

@router.get("/household/data")
def get_household_data(current_user: CurrentUser):
    """Get household data - role-based access"""
    
    if current_user.role == UserRole.ADMIN:
        # Admin can see all household data
        return {"data": "All household data"}
    elif current_user.role == UserRole.RESIDENT:
        # Resident can only see their household data
        if not current_user.household_id:
            raise HTTPException(400, "Resident not assigned to household")
        return {"data": f"Household {current_user.household_id} data"}
    else:
        raise HTTPException(403, "Invalid user role")
```

### 4. Using Authentication in Services

```python
from app.core.deps import SessionDep
from app.v1.features.auth.repository import AuthRepository

def some_business_logic(session: SessionDep, current_user: CurrentUser):
    """Example of using authentication in business logic"""
    
    # Get repository
    auth_repo = AuthRepository(session=session)
    
    # Verify user exists and is active
    user = auth_repo.get_user_by_id(current_user.user_id)
    if not user:
        raise HTTPException(404, "User not found")
    
    # Perform business logic with authenticated user
    return {"user_id": user.user_id, "action": "completed"}
```

## Configuration

### Environment Variables

```bash
# JWT Configuration
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database Configuration
DATABASE_URL=postgresql://user:password@localhost/dbname

# API Configuration
API_V1_STR=/api/v1
```

### Settings Configuration

The authentication system uses settings from `app/core/config.py`:

```python
class Settings(BaseSettings):
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    API_V1_STR: str = "/api/v1"
    
    class Config:
        env_file = ".env"
```

## Troubleshooting

### Common Issues

#### 1. "Không thể xác thực thông tin đăng nhập" (Cannot authenticate login information)
- **Cause**: Invalid or expired JWT token
- **Solution**: Re-login to get a new token

#### 2. "Tên đăng nhập hoặc mật khẩu không đúng" (Incorrect username or password)
- **Cause**: Wrong credentials or user doesn't exist
- **Solution**: Verify username and password

#### 3. "Người dùng không có đủ quyền hạn" (User doesn't have sufficient permissions)
- **Cause**: User role doesn't match endpoint requirements
- **Solution**: Check user role and endpoint requirements

#### 4. "Token không hợp lệ" (Invalid token)
- **Cause**: Malformed or expired password reset token
- **Solution**: Request a new password reset token

#### 5. "Authorization header missing"
- **Cause**: Missing Authorization header in request
- **Solution**: Include `Authorization: Bearer <token>` header

### Debug Tips

1. **Check Token Expiration**: Verify token hasn't expired
2. **Validate Secret Key**: Ensure SECRET_KEY is consistent
3. **Check User Role**: Verify user has correct role for endpoint
4. **Database Connection**: Ensure database is accessible
5. **Middleware Order**: Verify middleware is properly configured

### Testing Authentication

```python
import requests

# Test login
response = requests.post(
    "http://localhost:8000/api/v1/auth/login/access-token",
    data={"username": "admin", "password": "password"}
)
token = response.json()["access_token"]

# Test protected endpoint
headers = {"Authorization": f"Bearer {token}"}
response = requests.get(
    "http://localhost:8000/api/v1/auth/login/test-token",
    headers=headers
)
print(response.json())
```

## Security Best Practices

1. **Use HTTPS**: Always use HTTPS in production
2. **Secure Secret Key**: Use a strong, random secret key
3. **Token Expiration**: Set appropriate token expiration times
4. **Password Policy**: Enforce strong password requirements
5. **Rate Limiting**: Implement rate limiting for login attempts
6. **Audit Logging**: Log authentication events
7. **Regular Updates**: Keep dependencies updated
8. **Environment Variables**: Never commit secrets to version control

## Conclusion

The authentication system provides a robust, secure foundation for the apartment management API. It implements industry-standard practices including JWT tokens, bcrypt password hashing, and role-based access control. The layered architecture ensures maintainability and testability while providing comprehensive security features.

For additional information, refer to the individual component documentation and the main API documentation.
