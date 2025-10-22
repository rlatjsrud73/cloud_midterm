#  Flask API를 완성하세요.
# 요구사항:
# - 데이터 파일 경로: /app/data/data.json  (초기 내용: [])
# - GET  /api/records   : 저장된 데이터를 JSON으로 반환
# - POST /api/records   : {height, weight}를 받아 유효성 검사 후 누적 저장
# - GET  /api/download  : data.json 파일 다운로드


# ============================================================
# 필요한 라이브러리 임포트
# ============================================================
from flask import Flask, request, jsonify, send_file
# Flask: 웹 프레임워크
# request: 클라이언트에서 보낸 데이터를 받기 위한 객체
# jsonify: Python 딕셔너리/리스트를 JSON으로 변환
# send_file: 파일을 클라이언트에게 전송 (다운로드 기능)

from pathlib import Path
# Path: 파일 경로를 다루는 현대적인 방법

import json, os
# json: JSON 데이터 처리
# os: 운영체제 관련 기능 (사용 안 하지만 임포트됨)


# ============================================================
# Flask 앱 초기화 및 데이터 파일 설정
# ============================================================
app = Flask(__name__)
# Flask 애플리케이션 객체 생성
# __name__은 현재 모듈의 이름을 나타냄

DATA_PATH = Path("/app/data/data.json")
# 데이터를 저장할 JSON 파일의 경로 설정
# Docker 컨테이너 내부에서 /app/data/data.json 경로 사용
# Path 객체로 만들어서 파일 조작을 쉽게 함

DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
# DATA_PATH.parent: /app/data 디렉토리를 의미
# mkdir: 디렉토리 생성
# parents=True: 상위 디렉토리도 함께 생성 (/app이 없으면 /app도 생성)
# exist_ok=True: 디렉토리가 이미 존재해도 에러 발생 안 함

if not DATA_PATH.exists():
    DATA_PATH.write_text("[]", encoding="utf-8")
# 파일이 존재하지 않으면 빈 배열 []로 초기화
# write_text: 문자열을 파일에 직접 쓰기
# encoding="utf-8": 한글 등 유니코드 문자 처리를 위한 인코딩


# ============================================================
# 헬스 체크 엔드포인트 (서버가 살아있는지 확인)
# ============================================================
@app.get("/healthz")
# @app.get: GET 요청을 처리하는 데코레이터
# "/healthz": 이 함수가 처리할 URL 경로

def healthz():
    # 함수 이름: healthz (health check의 약자)
    return "ok", 200
    # "ok" 문자열과 200(성공) 상태 코드 반환
    # Docker나 쿠버네티스에서 컨테이너가 정상 동작하는지 확인용


# ============================================================
# GET /api/records - 저장된 전체 데이터 반환
# ============================================================
@app.get("/api/records")
# GET 요청을 /api/records 경로로 받음
# 브라우저에서 http://localhost:8080/api/records 접속 시 실행됨

def get_records():
    """
    저장된 모든 키/몸무게 기록을 JSON 배열로 반환하는 함수
    
    Returns:
        - 성공 시: JSON 배열과 200 상태 코드
        - 실패 시: 에러 메시지와 500 상태 코드
    """
    try:
        # 예외 처리 시작 (파일 읽기 실패 등을 대비)
        
        data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        # DATA_PATH.read_text(): 파일 내용을 문자열로 읽기
        # json.loads(): JSON 문자열을 Python 리스트로 변환
        # 예: "[{...}, {...}]" 문자열 → [{...}, {...}] 리스트
        
        return jsonify(data), 200
        # jsonify(data): Python 리스트를 JSON으로 변환하여 응답
        # 200: HTTP 상태 코드 (성공)
        # 브라우저는 [{height: 175, weight: 70}, ...] 형태로 받음
        
    except Exception as e:
        # 모든 예외(파일 없음, JSON 파싱 오류 등) 처리
        
        return jsonify({"error": str(e)}), 500
        # 에러 메시지를 JSON으로 반환
        # 500: 서버 내부 오류 상태 코드
        # 예: {"error": "파일을 찾을 수 없습니다"}


# ============================================================
# POST /api/records - 새로운 키/몸무게 데이터 저장
# ============================================================
@app.post("/api/records")
# POST 요청을 /api/records 경로로 받음
# JavaScript fetch()에서 POST 메서드로 데이터 전송 시 실행됨

def add_record():
    """
    클라이언트가 보낸 키/몸무게 데이터를 검증하고 저장하는 함수
    
    요청 본문 예시:
        {"height": 175.5, "weight": 70.2}
    
    Returns:
        - 성공 시: 저장 메시지와 전체 데이터, 201 상태 코드
        - 실패 시: 에러 메시지와 400 또는 500 상태 코드
    """
    try:
        # ========== 1단계: 요청 데이터 읽기 ==========
        record = request.json
        # request.json: 클라이언트가 보낸 JSON 데이터를 Python 딕셔너리로 변환
        # 예: {"height": 175, "weight": 70}
        
        
        # ========== 2단계: 필수 필드 존재 확인 ==========
        if not record or "height" not in record or "weight" not in record:
            # not record: 데이터가 None이거나 빈 딕셔너리인 경우
            # "height" not in record: height 키가 없는 경우
            # "weight" not in record: weight 키가 없는 경우
            
            return jsonify({"error": "height와 weight가 필요합니다"}), 400
            # 400: Bad Request (클라이언트 오류)
            # 브라우저에 에러 메시지 표시
        
        
        # ========== 3단계: 값 추출 ==========
        height = record["height"]
        weight = record["weight"]
        # 딕셔너리에서 height와 weight 값을 꺼냄
        # 이 시점에서는 숫자일 수도, 문자열일 수도 있음
        
        
        # ========== 4단계: 숫자 형변환 및 검증 ==========
        try:
            height = float(height)
            # float(): 문자열이나 정수를 실수로 변환
            # 예: "175" → 175.0, 175 → 175.0
            
            weight = float(weight)
            # 마찬가지로 몸무게를 실수로 변환
            
        except (ValueError, TypeError):
            # ValueError: 숫자로 변환할 수 없는 문자열 (예: "abc")
            # TypeError: None이나 리스트 등 변환 불가능한 타입
            
            return jsonify({"error": "height와 weight는 숫자여야 합니다"}), 400
            # 숫자가 아니면 에러 반환
        
        
        # ========== 5단계: 양수 검증 ==========
        if height <= 0 or weight <= 0:
            # 키나 몸무게가 0 이하인 경우 (음수나 0은 비현실적)
            
            return jsonify({"error": "height와 weight는 양수여야 합니다"}), 400
            # 양수가 아니면 에러 반환
        
        
        # ========== 6단계: 기존 데이터 읽기 ==========
        data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        # 파일에서 기존 데이터 배열을 읽어옴
        # 예: [{height: 170, weight: 65}, {height: 180, weight: 75}]
        
        
        # ========== 7단계: 새 데이터 추가 ==========
        data.append({"height": height, "weight": weight})
        # 리스트 끝에 새로운 딕셔너리 추가
        # append(): 리스트의 마지막에 요소 추가
        # 예: [..., {height: 175.0, weight: 70.0}]
        
        
        # ========== 8단계: 파일에 저장 ==========
        DATA_PATH.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), 
            encoding="utf-8"
        )
        # json.dumps(): Python 리스트를 JSON 문자열로 변환
        # ensure_ascii=False: 한글 등을 그대로 저장 (유니코드 이스케이프 안 함)
        # indent=2: 들여쓰기 2칸으로 보기 좋게 포맷팅
        # write_text(): 변환된 JSON 문자열을 파일에 쓰기
        
        
        # ========== 9단계: 성공 응답 반환 ==========
        return jsonify({"message": "저장 성공", "data": data}), 201
        # 201: Created (새 리소스 생성 성공)
        # message: 성공 메시지
        # data: 저장 후 전체 데이터 (브라우저에서 목록 업데이트에 사용)
        
    except Exception as e:
        # 예상치 못한 모든 에러 처리 (파일 쓰기 권한 없음 등)
        
        return jsonify({"error": str(e)}), 500
        # str(e): 예외 객체를 문자열로 변환
        # 500: Internal Server Error


# ============================================================
# GET /api/download - JSON 파일 다운로드
# ============================================================
@app.get("/api/download")
# GET 요청을 /api/download 경로로 받음
# 브라우저에서 이 URL 접속 시 파일 다운로드 시작됨

def download_json():
    """
    저장된 data.json 파일을 클라이언트에게 다운로드해주는 함수
    
    Returns:
        - 성공 시: JSON 파일과 200 상태 코드
        - 실패 시: 에러 메시지와 500 상태 코드
    """
    try:
        return send_file(
            str(DATA_PATH),
            # str(DATA_PATH): Path 객체를 문자열로 변환
            # send_file()은 문자열 경로를 필요로 함
            
            mimetype="application/json",
            # mimetype: 파일의 MIME 타입 지정
            # "application/json": 브라우저에게 이게 JSON 파일임을 알림
            
            as_attachment=True,
            # as_attachment=True: 브라우저에서 파일을 열지 않고 다운로드함
            # False이면 브라우저에서 바로 표시됨
            
            download_name="records.json"
            # download_name: 다운로드될 파일의 이름
            # 사용자가 받는 파일명이 "records.json"으로 설정됨
        )
        # send_file()은 파일 내용을 HTTP 응답으로 전송
        # 브라우저는 자동으로 파일 다운로드 다이얼로그 표시
        
    except Exception as e:
        # 파일이 없거나 읽기 권한이 없는 경우 등의 에러 처리
        
        return jsonify({"error": str(e)}), 500
        # 에러 발생 시 JSON 형태로 에러 메시지 반환


# ============================================================
# Flask 서버 실행 설정
# ============================================================
if __name__ == "__main__":
    # __name__ == "__main__": 이 파일이 직접 실행될 때만 아래 코드 실행
    # 다른 파일에서 import될 때는 실행 안 됨
    
    app.run(
        host="0.0.0.0",
        # host="0.0.0.0": 모든 네트워크 인터페이스에서 접속 허용
        # Docker 컨테이너 내부에서 외부 접속을 받기 위해 필수
        # "127.0.0.1"이면 컨테이너 내부에서만 접속 가능
        
        port=5000,
        # port=5000: 5000번 포트에서 서버 실행
        # docker-compose.yml의 포트 설정과 일치해야 함
        
        debug=True
        # debug=True: 개발 모드 활성화
        # 코드 수정 시 자동으로 서버 재시작
        # 에러 발생 시 자세한 디버그 정보 표시
        # 프로덕션 환경에서는 False로 설정해야 함
    )
