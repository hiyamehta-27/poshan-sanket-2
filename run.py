"""
One-command launcher for Poshan Sanket 2.0 (All-in-One Prototype).
Run: python run.py
Local URL: http://127.0.0.1:8000
"""
import uvicorn

if __name__ == "__main__":
    print("Starting Poshan Sanket 2.0 at http://127.0.0.1:8000")
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=False)
