from fastapi import FastAPI, Request
from supabase import create_client, Client
import os
from dotenv import load_dotenv

# 1. Load Secrets
load_dotenv()
url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)

app = FastAPI()

@app.get("/")
def home():
    return {"status": "Genie is Awake!"}

# 2. DIALOGFLOW WEBHOOK (Standard Async)
@app.post("/webhook")
async def webhook(request: Request):
    try:
        # Get the JSON from Dialogflow
        req = await request.json()
        
        # Extract intent safely
        intent = req.get('queryResult', {}).get('intent', {}).get('displayName', 'Unknown')
        print(f"----- WEBHOOK RECEIVED: {intent} -----")

        response_text = "I'm not sure how to help with that yet."

        # LOGIC: Check Database
        if intent == "Check_Student_Info":
            try:
                # 1. Query Supabase
                print("Querying Supabase...")
                # We simply run the query. If it blocks for 1 second, that's fine.
                response = supabase.table("students").select("*").eq("reg_no", "11223344").execute()
                
                # 2. Check results
                if response.data:
                    student = response.data[0]
                    response_text = f"Hi {student['name']}, you are in {student['course_name']} Semester {student['current_semester']}."
                    print(f"✅ Success: Found {student['name']}")
                else:
                    response_text = "I connected to the database, but couldn't find Student ID 11223344."
                    print("❌ Student not found.")

            except Exception as db_error:
                response_text = f"I connected to Python, but Supabase failed: {str(db_error)}"
                print(f"❌ Database Error: {db_error}")

        # Return response to Dialogflow
        return {
            "fulfillmentText": response_text
        }

    except Exception as e:
        # If ANYTHING crashes, tell the bot why
        print(f"❌ CRITICAL ERROR: {e}")
        return {
            "fulfillmentText": f"System Error: {str(e)}"
        }