from fastapi import FastAPI
from tasks import audit_app_task # Import the specific task

app = FastAPI()

@app.get("/")
def read_root():
    return {"status": "Civiquery Online"}

@app.post("/audit/{package_id}")
def run_audit(package_id: str):
    # .delay() pushes the job to the queue
    task = audit_app_task.delay(package_id)
    return {
        "task_id": task.id, 
        "status": "Audit Queued",
        "note": f"Check worker logs for {package_id} results"
    }