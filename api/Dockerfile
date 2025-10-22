version: '3.1.1'

services:
  # Flask API 서비스
  api:
    # Dockerfile을 사용하여 이미지 빌드
    build: 
      context: .                      # 빌드 컨텍스트: 현재 디렉토리 (프로젝트 루트)
      dockerfile: api/Dockerfile      # 사용할 Dockerfile 경로
    
    container_name: flask_api         # 컨테이너 이름 지정
    
    # 볼륨 마운트: 로컬 폴더와 컨테이너 내부 폴더 연결
    volumes:
      - ./data:/app/data              # 데이터 영속성을 위해 로컬 data 폴더를 컨테이너의 /app/data에 마운트
    
    # 네트워크 설정
    networks:
      - app-network                   # api와 web이 통신할 수 있도록 같은 네트워크에 연결
    
    # 포트 매핑: 호스트포트:컨테이너포트
    ports:
      - "5000:5000"                   # Flask 앱이 5000 포트에서 실행됨

  # Nginx 웹 서버 서비스
  web:
    image: nginx:alpine               # 공식 Nginx Alpine 이미지 사용 (경량화)
    
    container_name: nginx_web         # 컨테이너 이름 지정
    
    # 볼륨 마운트: 설정 파일과 정적 파일 연결
    volumes:
      - ./nginx/html:/usr/share/nginx/html          # HTML 파일들을 Nginx 기본 경로에 마운트
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf    # 커스텀 Nginx 설정 파일 마운트
      - ./nginx/mime.types:/etc/nginx/mime.types    # MIME 타입 설정 파일 마운트
    
    # 포트 매핑
    ports:
      - "8080:8080"                   # 호스트의 8080 포트를 컨테이너의 8080 포트에 연결
                                      # nginx.conf에서 listen 8080 설정과 일치해야 함
    
    # 의존성 설정
    depends_on:
      - api                           # api 서비스가 먼저 시작된 후 web 서비스 시작
    
    # 네트워크 설정
    networks:
      - app-network                   # api 서비스와 같은 네트워크에 연결하여 통신 가능하게 함

# 네트워크 정의
networks:
  app-network:
    driver: bridge                    # bridge 드라이버 사용: 같은 네트워크의 컨테이너끼리 통신 가능
                                      # web 컨테이너에서 api:5000 으로 접근 가능