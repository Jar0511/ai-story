# AI Story

로컬 단일 사용자용 AI 소설 창작 웹앱입니다.  
브라우저에서 캐릭터를 관리하고, 이야기방을 만들고, 직접 본문을 쓰거나 AI로 이어 쓰며, 추천 기능과 내부 요약까지 포함한 MVP 범위를 제공합니다.

현재 구조는 로컬 개인 사용을 전제로 하며, `docker compose`로 `frontend`, `backend`, `db`, `nginx`를 함께 실행하도록 구성되어 있습니다.

## 1. 프로젝트 개요

이 프로젝트는 다음 흐름을 한 앱 안에서 다루는 것을 목표로 합니다.

- 최초 1회 계정 설정
- API 키 등록 및 검증
- 캐릭터 생성, 수정, 삭제, JSON export/import
- 이야기방 생성, 수정, 삭제
- 블록 기반 세션 로그 관리
- AI 이어쓰기, 지시문 기반 생성, 피드백 기반 재생성
- 시작 소재 추천, 다음 전개 추천
- 긴 이야기용 내부 요약

앱은 단일 사용자 기준이며, 모든 삭제는 영구 삭제입니다.

## 2. 기술 스택

- Frontend: Next.js 15, React 19, TypeScript
- Backend: FastAPI, Python
- DB: PostgreSQL 16
- ORM / Migration: SQLAlchemy, Alembic
- Reverse Proxy: nginx
- Orchestration: Docker Compose
- AI Provider: OpenAI, Anthropic, Google adapter 구조

## 3. 실행 방법

### 요구사항

- Docker
- Docker Compose Plugin

### 실행 순서

1. 환경 변수 파일 생성

```bash
cp .env.example .env
```

2. 전체 서비스 빌드 및 실행

```bash
docker compose up --build
```

백그라운드 실행:

```bash
docker compose up --build -d
```

3. 브라우저 접속

- 앱 메인: `http://localhost/`
- 프론트 헬스체크: `http://localhost/api/frontend/health`
- 백엔드 헬스체크: `http://localhost/api/health`
- DB 헬스체크: `http://localhost/api/health/db`

### 참고

- nginx가 외부 진입점입니다.
- 브라우저의 `/api/...` 요청은 Next.js route handler가 backend로 프록시합니다.
- backend 컨테이너는 시작 시 `alembic upgrade head`를 먼저 실행합니다.

## 4. 환경 변수 설정 방법

기본 설정은 [.env.example](/home/owing/projects/ai-story/.env.example)에 들어 있습니다.  
로컬 실행은 보통 다음 두 단계면 충분합니다.

```bash
cp .env.example .env
```

필요하면 `.env` 값을 수정한 뒤 다시 실행합니다.

### 주요 환경 변수

- `POSTGRES_DB`: PostgreSQL 데이터베이스 이름
- `POSTGRES_USER`: PostgreSQL 사용자명
- `POSTGRES_PASSWORD`: PostgreSQL 비밀번호
- `DATABASE_URL`: backend에서 사용하는 SQLAlchemy 연결 문자열
- `UPLOAD_DIR`: 업로드 파일 저장 경로
- `SESSION_COOKIE_NAME`: 로그인 세션 쿠키 이름
- `SESSION_COOKIE_SECURE`: HTTPS 환경에서만 쿠키를 보내도록 할지 여부
- `API_KEY_ENCRYPTION_KEY`: API 키를 DB에 암호화 저장할 때 사용하는 키
- `PROVIDER_VALIDATION_TIMEOUT_SECONDS`: API 키 검증 요청 타임아웃
- `THUMBNAIL_MAX_SIZE_BYTES`: 캐릭터 썸네일 최대 허용 크기
- `STORY_SERVICE_PROMPT`: AI 본문 생성의 기본 서비스 프롬프트
- `STORY_GENERATION_MAX_CONTEXT_BLOCKS`: 생성 시 함께 보내는 최근 확정 블록 수
- `STORY_GENERATION_MAX_OUTPUT_TOKENS`: 생성 최대 출력 토큰 수
- `STORY_SUMMARY_TRIGGER_BLOCK_COUNT`: 내부 요약을 다시 시도할 기준 블록 수
- `STORY_SUMMARY_MAX_OUTPUT_TOKENS`: 내부 요약 최대 출력 토큰 수
- `STORY_SUMMARY_PROMPT`: 내부 요약 전용 시스템 프롬프트
- `NEXT_PUBLIC_APP_NAME`: 프론트 표시용 앱 이름
- `NEXT_PUBLIC_API_BASE_URL`: 브라우저에서 사용할 API 기본 경로
- `INTERNAL_API_BASE_URL`: Next 서버 컴포넌트와 프록시가 backend에 접근할 내부 주소

### 주의

- `API_KEY_ENCRYPTION_KEY`는 실제 운영에서는 새 키로 교체하는 것이 좋습니다.
- `.env.example` 값은 개발용 예시입니다.

## 5. 최초 실행 / 로그인 방법

### 최초 실행

앱을 처음 띄우고 `user_profile` 레코드가 없으면 `/setup`으로 이동합니다.

여기서 다음 값을 입력합니다.

- 닉네임
- 비밀번호

완료하면 최초 단일 사용자 계정이 생성되고 자동 로그인됩니다.

### 이후 로그인

- 이후부터는 `/login`에서 비밀번호만 입력하면 됩니다.
- 닉네임은 로그인 후 계정 설정 화면에서 변경할 수 있습니다.
- 비밀번호도 로그인 후 계정 설정 화면에서 변경할 수 있습니다.

### 세션 방식

- 서버 저장형 세션을 사용합니다.
- 브라우저에는 `HttpOnly` 세션 쿠키만 저장합니다.
- 쿠키에 `Max-Age`와 `Expires`를 두지 않아 브라우저 종료 시 로그아웃되는 방식입니다.

## 6. 주요 기능

### 6.1 인증과 계정 설정

- 최초 단일 사용자 계정 생성
- 비밀번호 로그인
- 로그아웃
- 닉네임 변경
- 비밀번호 변경

### 6.2 API 키 관리

지원 provider:

- OpenAI
- Anthropic
- Google

지원 기능:

- provider별 API 키 1개 저장
- 등록 / 수정 / 삭제
- 저장 전 또는 저장 시 유효성 검사
- DB에는 암호화된 형태로 저장
- 등록된 provider 기준 모델 목록 표시

구현 메모:

- API 키 원문은 응답에 노출하지 않습니다.
- 모델 목록은 외부 API 조회가 아니라 앱 내부 카탈로그 상수로 관리합니다.

### 6.3 캐릭터 관리

지원 기능:

- 캐릭터 생성 / 조회 / 수정 / 삭제
- 커스텀 필드 추가 / 수정 / 삭제
- 썸네일 업로드
- JSON export / import

기본 필드:

- 이름
- 나이
- 성별
- 외형
- 성격
- 사회적 관계/배경
- 자유 메모
- 공용 프롬프트

업로드 규칙:

- 허용 확장자: `jpg`, `jpeg`, `png`, `webp`
- 파일은 [storage/uploads/](/home/owing/projects/ai-story/storage/uploads/) 아래에 저장
- DB에는 파일 경로만 저장

Export / Import:

- 단건 export 지원
- import 시 기존 ID는 무시하고 새 캐릭터로 생성
- JSON에는 기본 필드와 커스텀 필드가 포함됨
- 썸네일 이미지는 현재 JSON에 포함하지 않음

### 6.4 API 키 등록 방법

1. 로그인 후 `/providers`로 이동
2. provider 선택
3. API 키 입력
4. 검증 또는 저장 수행
5. 유효한 키가 등록된 provider의 모델 목록 확인

이후 이야기 생성 화면에서는 등록된 유효 API 키 기준으로만 모델 선택이 가능합니다.

### 6.5 이야기방 관리

지원 기능:

- 이야기 생성 / 조회 / 수정 / 삭제
- 최근 수정순 목록 정렬
- 좌측 사이드바 목록 표시

이야기 생성 필수값:

- 제목
- 연결 캐릭터 1명
- 이야기별 시스템 프롬프트
- 모델 선택

현재 MVP에서는 이야기 1개당 캐릭터 1명만 연결합니다.

### 6.6 블록 기반 세션

블록 타입:

- `user_content`
- `user_instruction`
- `ai_content`

지원 기능:

- 이야기별 블록 목록 조회
- 사용자 본문 저장
- `order_index` 순서 관리
- 메인 세션 UI에서 로그 표시
- 블록 타입별 시각 구분

### 6.7 AI 본문 생성

지원 흐름:

- 그냥 계속 생성
- 한 줄 지시 후 생성
- 직전 AI 블록 피드백 후 재생성

프롬프트 계층:

1. 서비스 전체 프롬프트
2. 캐릭터 공용 프롬프트
3. 이야기 시스템 프롬프트
4. 내부 요약 `summary_text`
5. 최근 확정 블록 일부

생성 규칙:

- 창작 텍스트만 출력하도록 프롬프트를 구성
- `"네, 알겠습니다."` 같은 문구를 억제
- 재생성은 새 `ai_content` 블록을 추가하지 않고 직전 AI 블록을 덮어씀

### 6.8 추천 기능

지원 기능:

- 시작 소재 추천 3개
- 다음 전개 추천 3개

동작 방식:

- 추천안은 저장하지 않음
- 일회성 UI로만 표시
- 하나를 선택하면 입력창에 주입 가능
- 필요하면 수정 후 전송 가능
- 수정 없이 바로 전송도 가능

### 6.9 내부 요약

지원 기능:

- 확정 블록만 대상으로 내부 요약 갱신
- `story.summary_text`, `story.summary_block_cursor` 사용
- 일정 개수 이상의 새 확정 블록이 쌓이면 자동 요약 시도
- 요약 실패 시 최근 원문 블록만으로 생성 계속 진행

이 요약은 사용자 UI에 직접 노출하지 않습니다.

### 6.10 삭제 정책

- 모든 삭제는 영구 삭제
- 캐릭터 삭제 시 해당 캐릭터를 사용하는 이야기들도 함께 영구 삭제
- 캐릭터 삭제 전 확인 모달 표시
- 이야기 삭제 전 확인 모달 표시

## 7. 제한 사항

현재 README 기준 MVP 범위와 미구현 범위는 다음과 같습니다.

### 현재 MVP 범위

- 단일 사용자 인증
- 로컬 Docker 기반 실행
- provider별 API 키 등록 및 검증
- 캐릭터 관리
- 캐릭터 JSON export/import
- 이야기방 관리
- 블록 기반 세션 기록
- AI 본문 생성
- 추천 기능
- 내부 요약

### 아직 하지 않은 것

- 다중 사용자
- OAuth
- 비밀번호 분실 복구
- API 키 사용량 추적
- 캐릭터 / 이야기 대량 백업 복원
- 이미지 포함 패키지 export/import
- 추천 히스토리 저장
- 장면별 다중 요약 체계
- 스트리밍 최적화
- 다중 후보 버전 저장
- 휴지통 / 복구 기능
- 감사 로그 UI

### 운영 관점 제한

- 로컬 개인 사용을 전제로 함
- 기본 `.env.example`는 개발 편의용 값 포함
- 실서비스 수준의 보안 설정, 배포 설정, 모니터링은 아직 미완성

## 8. 향후 확장 아이디어

- 다중 캐릭터 이야기 구조와 조인 테이블 도입
- 생성 결과 버전 관리와 비교 UI
- 이야기 요약 / 장면 요약 / 인물 상태 요약 분리
- 추천안 품질 제어 프리셋
- 캐릭터 프롬프트 템플릿화
- 업로드 자산 관리 확장
- 이야기 export/import
- 자동 저장, 임시 초안, 세션 복원
- 운영용 로그와 관리자 진단 화면
- 테스트 코드 및 CI 정비

## 부록

### 주요 경로

- frontend: [frontend/](/home/owing/projects/ai-story/frontend)
- backend: [backend/](/home/owing/projects/ai-story/backend)
- nginx 설정: [nginx/default.conf](/home/owing/projects/ai-story/nginx/default.conf)
- 업로드 저장소: [storage/uploads/](/home/owing/projects/ai-story/storage/uploads)
- Compose 설정: [docker-compose.yml](/home/owing/projects/ai-story/docker-compose.yml)
- 환경 변수 예시: [.env.example](/home/owing/projects/ai-story/.env.example)

### DB / 마이그레이션 메모

- ORM: SQLAlchemy
- migration: Alembic
- backend 시작 시 `alembic upgrade head` 자동 실행

수동 실행 예시:

```bash
docker compose exec backend alembic upgrade head
```

새 migration 생성 예시:

```bash
docker compose exec backend alembic revision -m "add some table"
```
