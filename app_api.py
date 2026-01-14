import os
import traceback
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from autogen import GroupChatManager
from dotenv import load_dotenv
from agents import create_groupchat

load_dotenv()

app = FastAPI()

# LLM設定
llm_config = {
  "config_list": [
    {
      "model": os.getenv("DEPLOYMENT_NAME"),
      "api_type": "azure",
      "api_key": os.getenv("API_KEY"),
      "base_url": os.getenv("API_ENDPOINT"),
      "api_version": os.getenv("API_VERSION"),
    }
  ]
}

# リクエストボディモデル
class QueryRequest(BaseModel):
  userQuery: str

@app.post("/query")
async def query_agents(request: QueryRequest):

  try:
    if not request.userQuery.strip():
      raise HTTPException(status_code=400, detail="userQuery is required.")

    groupchat = create_groupchat([
      "オーケストレーター",
      "エージェントA",
      "エージェントB",
      "エージェントC"
    ])

    manager = GroupChatManager(groupchat=groupchat, llm_config=llm_config)

    # initiate_chat を実行
    groupchat.agents[0].initiate_chat(manager, message=request.userQuery)

    # オーケストレーターの最後の発言を返す
    for msg in reversed(groupchat.messages):
      if msg["name"] == "オーケストレーター" and "【議論終了】" in msg["content"]:
        return {"response": msg["content"]}

    return {"response": "議論は完了しませんでした。"}

  except Exception as e:
    print("ERROR OCCURRED")
    print(e)
    traceback.print_exc() # ← Render のログにスタックトレースを出す
    raise HTTPException(status_code=500, detail=str(e))

