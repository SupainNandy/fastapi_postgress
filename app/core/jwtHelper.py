import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from jose import jwt, JWTError
from fastapi import HTTPException, status

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "my_superkey_secrect_key")
ALGORITHM = "HS256"

# Expiry times
ACCESS_TOKEN_EXPIRE_IN_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7


# 1. Create Access Token (Short-lived: 30 minutes)
def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()

    if expires_delta:
        expires = datetime.now(timezone.utc) + expires_delta
    else:
        expires = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_IN_MINUTES)

    # "type": "access" add karte hain taaki access aur refresh token mix na ho sakein
    to_encode.update({"exp": expires, "type": "access"})

    encoded_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_token


# 2. Create Refresh Token (Long-lived: 7 days)
def create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()

    if expires_delta:
        expires = datetime.now(timezone.utc) + expires_delta
    else:
        expires = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    # "type": "refresh" mark karein
    to_encode.update({"exp": expires, "type": "refresh"})

    encoded_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_token


# 3. Verify Access Token
def verify_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token=token, key=SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type: Expected access token"
            )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials / Invalid access token"
        )


# 4. Verify Refresh Token
def verify_refresh_token(token: str) -> dict:
    try:
        payload = jwt.decode(token=token, key=SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type: Expected refresh token"
            )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token. Please login again."
        )


if __name__ == "__main__":
    print("Testing JWT Helper...")

    # Access Token Test
    access_token = create_access_token({"sub": "user@example.com"})
    print("\n[+] Access Token Created:\n", access_token)
    access_payload = verify_access_token(access_token)
    print("[+] Access Payload:", access_payload)

    # Refresh Token Test
    refresh_token = create_refresh_token({"sub": "user@example.com"})
    print("\n[+] Refresh Token Created:\n", refresh_token)
    refresh_payload = verify_refresh_token(refresh_token)
    print("[+] Refresh Payload:", refresh_payload)

    print("\n All tests passed successfully!")
