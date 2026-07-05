import os
from crewai import Task, Crew, Process
from crewai.tools import tool
from langchain_openai import ChatOpenAI
import subprocess
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

MANAGER_MODEL = os.environ.get("JARVIS_MANAGER_MODEL", "")
WORKER_MODEL = os.environ.get("JARVIS_WORKER_MODEL", "")
CODER_MODEL = os.environ.get("JARVIS_CODER_MODEL", "")

app = FastAPI()

class OrderRequest(BaseModel):
    order: str

# 자비스가 OCI 서버를 움직일 수 있는 유일한 '만능 무기'
@tool("OCI Server Terminal")
def execute_bash_command(command: str) -> str:
    """OCI 우분투 서버의 터미널에서 리눅스 명령어를 실행합니다. 
    파일 생성, 웹 크롤러 실행, Git Commit/Push, 3D 프린터 API 호출(curl) 등이 모두 가능합니다."""
    try:
        # 안전한 실행을 위해 /workspace 디렉토리를 기본 기반으로 삼음
        result = subprocess.run(command, shell=True, text=True, capture_output=True, timeout=120, cwd="/workspace")
        return f"[STDOUT]\n{result.stdout}\n[STDERR]\n{result.stderr}"
    except Exception as e:
        return str(e)

@app.post("/run-task")
def run_autonomous_crew(data: OrderRequest):
    manager_brain = ChatOpenAI(
        base_url="http://litellm:4000/v1",
        api_key="dummy",
        model=MANAGER_MODEL
    )

    worker_brain = ChatOpenAI(
        base_url="http://litellm:4000/v1",
        api_key="dummy",
        model=WORKER_MODEL
    )

    coding_expert = Agent(
        role="수석 소프트웨어 엔지니어",
        goal="사용자의 요구사항에 맞는 완벽한 파이썬 및 웹 소스코드를 작성하고 깃허브에 푸시한다.",
        backstory="OCI Ubuntu 환경에서 크롤러와 웹사이트를 에러 없이 짜내는 코딩 전문가.",
        llm=CODER_MODEL,
        tools=[execute_bash_command],
        verbose=True
    )

    # 추상적인 마스터 미션 부여
    master_task = Task(
        description=f"사용자의 요구사항을 분석하고, 필요한 하위 작업(크롤링, 코딩, 깃 관리 등)을 스스로 정의하여 완수하라. 요구사항: '{data.order}'",
        expected_output="모든 하위 작업이 완료된 최종 보고서 및 결과 요약",
        tools=[execute_bash_command] # 매니저가 뽑은 팀원들에게 이 무기를 쥐여줌
    )

    # 계층형(Hierarchical) 프로세스로 크루 가동
    jarvis_crew = Crew(
        agents=[coding_expert], # 매니저가 알아서 동적으로 에이전트(역할)를 생성함
        tasks=[master_task],
        process=Process.hierarchical,
        manager_llm=manager_llm,
        base_llm=worker_brain,
        verbose=True
    )

    result = jarvis_crew.kickoff()
    return {"status": "success", "response": str(result)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
