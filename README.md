# 🇨🇳 중국 마케팅 캠페인 AI 분석 시스템

OpenAI를 활용한 중국 마케팅 캠페인 자동 분석 및 보고서 생성 시스템

## 🚀 기능

- **인플루언서 분석**: 도인/틱톡, 샤오홍슈 플랫폼별 KOL 티어 성과 분석
- **미디어 분석**: IQIYI, YOUKU, WECHAT, WEIBO 등 미디어 채널별 광고 효율성 분석  
- **PR 분석**: BRAND ENDORSER, AMBASSADORS 등 PR 방법별 효과성 분석
- **종합 분석**: 3개 분석 결과를 통합한 전략적 인사이트 제공
- **AI 자동 보고서**: 마크다운 형태의 전문적인 분석 보고서 자동 생성
- **스키마 기반 분석**: 테이블 칼럼별 의미를 정확히 반영한 정밀 분석

## 📋 요구사항

- Python 3.8+
- Snowflake 데이터베이스 (FNF.OS 스키마)
- OpenAI API 키

## 📊 데이터 스키마

### 🗃️ FNF.OS 테이블 구조
- **CHN_MKT**: 인플루언서 마케팅 (KOL, 플랫폼, 티어, 참여율, CPE 등)
- **CHN_MKT_MEDIA**: 미디어 광고 (예상/실제 성과, CTR, 벤치마크 등)
- **CHN_MKT_PR**: PR 마케팅 (방법별, 티어별, OA vs Non-OA 등)

### 📋 스키마 관리
- **`analysis/table_schemas.py`**: 모든 칼럼의 의미와 계산식 정의
- **분석 정확도 향상**: LLM에게 데이터 구조와 의미를 명확히 전달
- **유지보수성**: 칼럼 설명 변경 시 한 곳에서 관리

## 🛠️ 설치 및 설정

### 1. 저장소 클론 및 가상환경 설정

```bash
# 저장소 클론
git clone https://github.com/your-username/mkt_cn.git
cd mkt_cn

# 가상환경 생성 (Python 3.8+ 필요)
python -m venv venv

# 가상환경 활성화
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt
```

### 2. 환경변수 설정

⚠️ **중요**: 가상환경이 활성화된 상태에서 진행하세요!

#### 방법 1: .env 파일 사용 (권장)

1. `.env` 파일을 직접 생성하거나 기존 파일 수정:
```bash
# .env 파일 생성
touch .env
```

2. `.env` 파일을 편집하여 실제 값 입력:
```bash
# 필수 설정
OPENAI_API_KEY=your_openai_api_key_here

# Snowflake 설정 (필수)
SNOWFLAKE_ACCOUNT=your_account.region.cloud
SNOWFLAKE_USER=your_snowflake_user
SNOWFLAKE_PASSWORD=your_snowflake_password
SNOWFLAKE_DATABASE=your_database
SNOWFLAKE_SCHEMA=your_schema
SNOWFLAKE_WAREHOUSE=your_warehouse

# 선택적 설정
OPENAI_MODEL_VERSION=gpt-4-turbo-preview
MAX_TOKENS=4000
TEMPERATURE=0.7
```

#### 방법 2: 환경변수 직접 설정

```bash
export OPENAI_API_KEY="your_openai_api_key_here"
export SNOWFLAKE_ACCOUNT="your_account.region.cloud"
export SNOWFLAKE_USER="your_snowflake_user"
export SNOWFLAKE_PASSWORD="your_snowflake_password"
export SNOWFLAKE_DATABASE="your_database"
export SNOWFLAKE_SCHEMA="your_schema"
export SNOWFLAKE_WAREHOUSE="your_warehouse"
```

### 3. Snowflake 데이터베이스 설정

Snowflake에서 마케팅 캠페인 테이블을 생성하세요:

```sql
-- 마케팅 캠페인 테이블 생성 예시
CREATE TABLE marketing_campaigns (
    campaign_id NUMBER AUTOINCREMENT PRIMARY KEY,
    campaign_name VARCHAR(255),
    brand_name VARCHAR(100),
    campaign_type VARCHAR(50),
    marketing_channel VARCHAR(50),
    start_date DATE,
    end_date DATE,
    budget NUMBER(15,2),
    impressions NUMBER,
    clicks NUMBER,
    conversions NUMBER,
    revenue NUMBER(15,2),
    target_audience TEXT,
    region VARCHAR(50),
    platform VARCHAR(50)
);
```

## 🎯 사용법

⚠️ **중요**: 항상 가상환경을 활성화한 후 실행하세요!

```bash
# 가상환경 활성화 (매번 실행 전 필요)
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 전체 분석 실행
```bash
python main.py
```

### 개별 분석 실행
```bash
# 인플루언서 분석만
python main.py --analysis-type influencer

# 미디어 분석만
python main.py --analysis-type media

# PR 분석만
python main.py --analysis-type pr

# 종합 분석만
python main.py --analysis-type comprehensive

# 모든 분석 실행
python main.py --analysis-type all
```

### 분석 모듈 직접 실행
```bash
python analysis/china_marketing_analysis.py
```

## 📁 프로젝트 구조

```
mkt_cn/
├── settings/
│   ├── __init__.py
│   └── config.py              # 환경변수 및 설정 관리
├── utils/
│   ├── __init__.py
│   └── sql_util.py            # 데이터베이스 연결 유틸리티
├── analysis/
│   ├── __init__.py
│   ├── china_marketing_analysis.py  # 메인 중국 마케팅 분석 클래스
│   ├── table_schemas.py       # 테이블 스키마 정의
│   ├── sales_analysis.py      # 참고용 매출 분석 클래스
│   └── output_md/             # 분석 결과 마크다운 파일
├── main.py                    # 메인 실행 스크립트
├── requirements.txt           # 패키지 의존성
├── .env                      # 환경변수 설정 (로컬에서 생성)
├── .gitignore                # Git 제외 파일 설정
└── README.md                 # 프로젝트 문서
```

## 📄 출력 파일

분석 결과는 `analysis/output_md/` 디렉토리에 마크다운 파일로 저장됩니다:

- `중국_인플루언서_분석.md` - 인플루언서 티어별 성과 분석
- `컨텐츠_형식별_효율성_분석.md` - 이미지 vs 영상 효율성 분석
- `중국_미디어_분석.md` - 미디어 채널별 광고 효과 분석  
- `중국_PR_분석.md` - PR 방법별 효과성 분석
- `PR_컨텐츠_형식별_효율성_분석.md` - PR 컨텐츠 형식별 분석
- `중국 마케팅 캠페인 종합 분석.md` - 종합 분석 보고서

## 🔧 기술 스택

- **AI**: OpenAI GPT-4, Claude (선택사항)
- **데이터 처리**: Polars, Pandas
- **데이터베이스**: Snowflake
- **환경변수**: python-dotenv
- **언어**: Python 3.8+

## 🔒 보안 주의사항

- `.env` 파일은 절대 버전 관리에 포함하지 마세요
- API 키는 안전하게 관리하세요
- 데이터베이스 접근 권한을 적절히 설정하세요

## 🐛 문제 해결

### 자주 발생하는 오류

1. **"ModuleNotFoundError" 또는 패키지 관련 오류**
   - 가상환경이 활성화되어 있는지 확인
   - `pip install -r requirements.txt` 재실행

2. **"OpenAI API 키가 설정되지 않았습니다"**
   - `.env` 파일에 `OPENAI_API_KEY` 설정 확인
   - 환경변수가 올바르게 로드되는지 확인

2. **"Snowflake 연결 정보가 불완전합니다"**
   - `.env` 파일에 모든 Snowflake 설정이 있는지 확인
   - SNOWFLAKE_ACCOUNT, USER, PASSWORD, DATABASE, SCHEMA, WAREHOUSE 모두 설정 필요

3. **"Snowflake 라이브러리가 설치되지 않았습니다"**
   - `pip install snowflake-sqlalchemy` 실행
   - requirements.txt 전체 재설치: `pip install -r requirements.txt`

## 📞 지원

문제가 발생하거나 문의사항이 있으시면 이슈를 생성해주세요.
