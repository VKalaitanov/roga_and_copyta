from fastapi import APIRouter, Depends
from fastapi import Header, HTTPException, status
import os

API_KEY = os.getenv("API_KEY")

def api_key_auth(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid API Key")

class SecureAPIRouter(APIRouter):
    def add_api_route(self, path: str, endpoint, **kwargs):
        dependencies = kwargs.pop("dependencies", []) or []
        dependencies.append(Depends(api_key_auth))
        super().add_api_route(path, endpoint, dependencies=dependencies, **kwargs)
